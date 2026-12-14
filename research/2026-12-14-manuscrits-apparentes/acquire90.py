"""Rate limited acquisition of enumerated public research images. No implicit downloads."""
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit
from PIL import Image
from io import BytesIO
import argparse
import csv
import hashlib
import re
import subprocess
import time

HOME = Path(__file__).resolve().parent
RATE = {"tulip.hort.purdue.edu": 0.76, "iiif.bodleian.ox.ac.uk": 1.2, "digi.vatlib.it": 10.1,
        "bl.digirati.io": 1.2, "www.e-manuscripta.ch": 1.4, "weblioteca.uv.es": 1.4,
        "collections.library.yale.edu": 1.4, "improntedigitali.unifi.it": 1.8,
        "iiif.wellcomecollection.org": 30.2}


def sources(filename="external.csv"):
    with (HOME / "catalogues" / filename).open(encoding="utf8", newline="") as fh:
        return list(csv.DictReader(fh))


def check(name, data):
    if not data.startswith(b"\xff\xd8") or len(data) > 13000000:
        raise ValueError(name)
    with Image.open(BytesIO(data)) as pic:
        w, h = pic.size
        pic.verify()
    return dict(sha256=hashlib.sha256(data).hexdigest(), bytes=len(data), width=w, height=h)


def fetch(url):
    response = subprocess.run(["curl", "-q", "-sS", "--proto", "=https", "--max-filesize", "13000000",
                               "--max-time", "55", "--connect-timeout", "16", "-w", "%{http_code}", "--url", url],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    data, code = response.stdout[:-3], response.stdout[-3:]
    if response.returncode or code != b"200":
        return None, f"curl {response.returncode} http {code.decode('ascii','replace')}"
    return data, "ok"


def job(out, host, jobs, remote, wanted):
    done, errors, missing, failures, stop = 0, 0, 0, 0, False
    prev = -1e10
    result = []
    for row in jobs:
        item = row["item"]
        name = item + ".jpg"
        path = out / name
        if path.is_symlink():
            raise ValueError(path)
        found = path.exists()
        if not found and (not remote or stop):
            missing += 1
            continue
        if found:
            blob = path.read_bytes()
        else:
            time.sleep(max(0., prev + RATE[host] - time.monotonic()))
            prev = time.monotonic()
            blob, status = fetch(row["url"])
            if not blob:
                failures += 1
                errors += 1
                print(item, status, flush=True)
                if failures >= 3 or status.endswith(("403", "429", "401")):
                    stop = True
                continue
        try:
            entry = check(name, blob)
        except (ValueError, OSError):
            print(item, "failed JPEG check", flush=True)
            errors += 1
            failures += 1
            if failures >= 3:
                stop = True
            continue
        if wanted and (item not in wanted or entry["sha256"] != wanted[item]):
            errors += 1
            print(item, "unexpected hash", flush=True)
            continue
        if not found:
            with path.open("xb") as f:
                f.write(blob)
        failures = 0
        result.append(dict(item=item, **entry))
        done += 1
        if remote and done % 100 == 0:
            print(host, done, len(jobs), flush=True)
    print(host, done, "ok", errors, "errors", missing, "absent", flush=True)
    return result


def acquire(rows, folder, download, wanted=None):
    groups = defaultdict(list)
    used = set()
    for row in rows:
        if not row["url"]:
            continue
        entry = urlsplit(row["url"])
        if entry.scheme != "https" or entry.netloc not in RATE:
            raise ValueError(entry.netloc)
        n = row["item"]
        if not re.fullmatch(r"[a-z0-9]+-[0-9]{4}", n) or n in used:
            raise ValueError(n)
        used.add(n)
        groups[entry.netloc].append(row)
    priority = ("ott", "astro", "pal", "vat", "ox", "apul", "jac", "m652", "nap")
    def order(r):
        return priority.index(r["book"]) if r["book"] in priority else len(priority)
    if download:
        folder.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=7) as pool:
        operations = [pool.submit(job, folder, domain, sorted(tasks, key=order), download, wanted)
                      for domain, tasks in groups.items()]
        results = [entry for op in operations for entry in op.result()]
    return sorted(results, key=lambda t: t["item"]), len(used)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--download", action="store_true")
    p.add_argument("--catalogue", default="external.csv", choices=["external.csv", "yale.csv", "supplement.csv", "ross.csv"])
    p.add_argument("--books", nargs="+")
    p.add_argument("--save", type=Path, help="New receipt. Does not overwrite.")
    opt = p.parse_args()
    rows = [r for r in sources(opt.catalogue) if not opt.books or r["book"] in opt.books]
    path = HOME / "catalogues" / ("hash-" + opt.catalogue)
    wanted = {r["item"]: r["sha256"] for r in sources(path.name)} if path.exists() else None
    if wanted is not None:
        rows = [r for r in rows if r["item"] in wanted]
    if not rows:
        raise ValueError("No eligible items")
    results, total = acquire(rows, opt.folder, opt.download, wanted)
    if results and opt.save:
        with opt.save.open("x", newline="", encoding="utf8") as file:
            w = csv.DictWriter(file, list(results[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(results)
    print(len(results), "files checked of", total)
    if len(results) != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
