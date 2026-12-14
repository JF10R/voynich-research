"""Recorded two-stroke crossings, interventions on the paths and explicit forward models."""
from collections import Counter
from io import BytesIO
import zipfile
import sys
import numpy as np
import cv2

from data89 import SOURCES, checked, create, digest, dump, table


def paths(data):
    raw = data.decode("ascii").strip().splitlines()
    assert raw[0] == "START" and raw[-1] == "BREAK"
    traces, one = [], []
    for s in raw[1:]:
        if s == "BREAK":
            if not one:
                return []
            traces.append(np.array(one))
            one = []
        else:
            x, y, t = map(float, s.split(","))
            one.append((x, -y, t))
    return traces


def select(traces):
    """Only trace coordinates used here. One fully recorded pair per included drawing."""
    if len(traces) != 2 or min(map(len, traces)) < 3:
        return None
    h, v = [s[:, :2] for s in traces]  # any pair of actual strokes, isolated from the rest of the sign
    h_first = bool(np.ptp(h[:, 0]) > np.ptp(v[:, 0]))
    if not h_first:
        h, v = v, h
    h, v = h.copy(), v.copy()
    # Nearly axial but possibly curved. Orient the geometry, preserving execution order separately.
    if h[-1, 0] < h[0, 0]:
        h = h[::-1]
    if v[-1, 1] < v[0, 1]:
        v = v[::-1]
    for p in (h, v[:, ::-1]):
        if p[-1, 0] - p[0, 0] < 26 or np.ptp(p[:, 1]) > .25 * np.ptp(p[:, 0]):
            return None
        if np.diff(p[:, 0]).min() < -1 or (np.maximum.accumulate(p[:, 0])-p[:, 0]).max() > 1.3:
            return None
    # Find an actual segment intersection, avoiding division by zero at coincident samples.
    a, b = np.diff(h, axis=0), np.diff(v, axis=0)
    cross = lambda a, b: a[..., 0]*b[..., 1] - a[..., 1]*b[..., 0]
    det = cross(a[:, None, :], b)
    diff = v[None, :-1, :] - h[:-1, None, :]
    with np.errstate(divide="ignore", invalid="ignore"):
        s = cross(diff, b) / det
        t = cross(diff, a[:, None, :]) / det
    hits = np.argwhere((s >= 0) & (s <= 1) & (t >= 0) & (t <= 1))
    if len(hits) == 0:
        return None
    points = np.asarray([h[i] + s[i, j] * a[i] for i, j in hits])
    if np.ptp(points, axis=0).max() > .01:
        return None
    h, v = h - points[0], v - points[0]
    if min(-h[0, 0], h[-1, 0], -v[0, 1], v[-1, 1]) < 11:
        return None
    # Subdivide at the measured crossing and at the edges of the excision before rendering.
    h = np.insert(h, hits[0, 0] + 1, (0., 0.), axis=0)
    for edge in (-6/1.35, 6/1.35):
        idx = int(np.flatnonzero(h[:, 0] >= edge)[0])
        diff = h[idx] - h[idx - 1]
        h = np.insert(h, idx, h[idx-1] + diff * (edge-h[idx-1, 0])/diff[0], axis=0)
    return h, v, h_first


R = 20
AA = 4


def paint(p):
    """Rounded, constant-diameter pen. Draw each segment with both caps independently."""
    m = np.zeros(((2 * R + 1) * AA,) * 2, np.uint8)
    for a, b in zip(p, p[1:]):
        cv2.line(m, a, b, 255, thickness=4 * AA)
    return m


def frame(p):
    return np.rint((1.35 * p + R + .5) * AA - .5).astype(np.int32)


def labels(h, v, h_first, rng):
    q, r = frame(h), frame(v)
    k = int(np.argmin(np.linalg.norm(h, axis=1)))
    assert 0 < k < len(q)-1
    bar, stem = paint(q), paint(r)
    halves = (paint(q[:k+1]), paint(q[k:]))
    # One real or two artificial strokes, touching. Re-render both rather than reusing the full stroke.
    lifted = np.maximum(*halves)
    assert np.array_equal(lifted, bar)
    left = q[:int(np.argmin(np.abs(h[:, 0] * 1.35 + 6))) + 1]
    right = q[int(np.argmin(np.abs(h[:, 0] * 1.35 - 6))):]
    assert len(left) >= 2 and len(right) >= 2
    broken = np.maximum(paint(left), paint(right))
    noise = rng.normal(0, 7, (2*R+1, 2*R+1))

    def expose(b, first, differential):
        stages = ((b, 94 if differential else 137), (stem, 180 if differential else 137))
        m = np.zeros_like(stem)
        for mask, amount in (stages if first else stages[::-1]):
            m[mask != 0] = amount
        x = cv2.resize(m, (2*R+1, 2*R+1), interpolation=cv2.INTER_AREA)
        x = cv2.GaussianBlur(x, (5, 5), .65)
        return np.clip(np.rint(x + noise), 0, 255).astype(np.uint8)

    return (expose(bar, h_first, False), expose(lifted, h_first, False),
            expose(bar, not h_first, False), expose(broken, h_first, False),
            expose(bar, h_first, True), expose(bar, not h_first, True))


def bridge(x):
    """Near-horizontal 8-connected path from left to right edge of the central stripe."""
    band = x[R-6:R+7, R-10:R+11] >= 65
    reach = band[:, 0]
    for j in range(1, band.shape[1]):
        reach = (reach | np.r_[False, reach[:-1]] | np.r_[reach[1:], False]) & band[:, j]
    return int(reach.any())


def order(x):
    """Central darkness for the deliberately differential opaque medium."""
    return bool(x[R-1:R+2, R-1:R+2].mean() > 137)


def run(part, out):
    if part not in ("background", "evaluation"):
        raise ValueError(part)
    rng = np.random.default_rng(89301 if part == "background" else 89302)
    count = Counter()
    rows = []
    with zipfile.ZipFile(BytesIO(checked(SOURCES / f"strokes_{part}.zip"))) as z:
        for n in sorted(z.namelist()):
            if not n.startswith("strokes_"+part+"/") or not n.endswith(".txt"):
                continue
            count["individual_drawings"] += 1
            data = z.read(n)
            if data.count(b"BREAK") < 2:
                continue
            count["at_least_two_strokes"] += 1
            traces = paths(data)
            # First eligible pair in chronological order, one observation per character drawing.
            hits = ((i, j, sel) for i in range(len(traces)) for j in range(i+1, len(traces))
                    if (sel := select([traces[i], traces[j]])) is not None)
            pick = next(hits, None)
            if pick is None:
                continue
            i, j, (h, v, first) = pick
            plain, split, reverse, broken, positive, other = labels(h, v, first, rng)
            same_lift, same_order = np.array_equal(plain, split), np.array_equal(plain, reverse)
            row = dict(drawing=n, i=i+1, j=j+1, first="bar" if first else "stem", n_bar=len(h)-3, n_stem=len(v),
                       bar_visible=bridge(plain), gap_visible=1-bridge(broken),
                       equal_lift=int(same_lift), equal_order=int(same_order),
                       order_positive=int(order(positive) == first),
                       order_positive_reversed=int(order(other) != first),
                       mono_correct_of_two=int(order(plain) == first) + int(order(reverse) != first),
                       sha256= digest(plain.tobytes()), gap_sha256=digest(broken.tobytes()))
            rows.append(row)
    count.update({"retained": len(rows), "real_bar_first": sum(r["first"]=="bar" for r in rows),
                  "real_stem_first": sum(r["first"]=="stem" for r in rows),
                  "alphabets": len(set(r["drawing"].split("/")[1] for r in rows))})
    for name in ("bar_visible", "gap_visible", "equal_lift", "equal_order", "order_positive",
                 "order_positive_reversed", "mono_correct_of_two"):
        count[name] = sum(r[name] for r in rows)
    count["pass_positive"] = (len(rows) >= 60 and min(count[k] for k in
        ("bar_visible", "gap_visible", "order_positive", "order_positive_reversed")) >= .9*len(rows))
    count["collision"] = count["equal_lift"] == count["equal_order"] == len(rows) > 0
    print(dict(count))
    table(out / "drawings.csv", rows)
    dump(out / "summary.json", dict(count))


if __name__ == "__main__":
    run(sys.argv[1], create(sys.argv[2]))
