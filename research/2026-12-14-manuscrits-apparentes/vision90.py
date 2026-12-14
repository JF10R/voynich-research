"""Small CPU inference path for the pinned, frozen DINOv2-S/14 checkpoint.

No downloaded code. Only the public binary parameter file is needed.
The caller supplies the pixels. See METHODS.md for the preprocessing and sources.
"""
from pathlib import Path
import hashlib
import json
import struct

import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

WEIGHTS = "ae1e99fcefd534ed978cdeb8326f08030c96e28b7a81ffcbc98a857c84d14be1"


def load(path):
    b = Path(path).read_bytes()
    if hashlib.sha256(b).hexdigest() != WEIGHTS:
        raise ValueError("Unexpected DINOv2-S/14 checkpoint")
    (n,) = struct.unpack_from("<Q", b)
    table = json.loads(b[8:8+n])
    tensors = {}
    for k, v in table.items():
        if k == "__metadata__":
            continue
        start, end = v["data_offsets"]
        assert v["dtype"] == "F32" and end - start == 4 * np.prod(v["shape"])
        a = np.frombuffer(b, "<f4", (end - start) // 4, 8 + n + start)
        tensors[k] = torch.from_numpy(a.copy().reshape(v["shape"]))
    assert len(tensors) == 223
    return tensors


def encode_rgb(images):
    array = np.stack([np.asarray(im.convert("RGB").resize((224, 224), Image.Resampling.BICUBIC))
                      for im in images])
    x = torch.from_numpy(array).permute(0, 3, 1, 2).contiguous() / 255.
    mean = torch.tensor([.485, .456, .406]).view(1, 3, 1, 1)
    sd = torch.tensor([.229, .224, .225]).view(1, 3, 1, 1)
    return (x - mean) / sd


class Small:
    def __init__(self, checkpoint):
        self.weights = w = load(checkpoint)
        self.qkv = []
        for layer in range(12):
            root = f"encoder.layer.{layer}.attention.attention."
            self.qkv.append(tuple(torch.cat([w[root + k + "." + t] for k in ("query", "key", "value")])
                                  for t in ("weight", "bias")))
        p = w["embeddings.position_embeddings"]
        g = p[:, 1:].reshape(1, 37, 37, 384).permute(0, 3, 1, 2)
        # Fixed square grid. Original positional interpolation with offset 0.1.
        q = F.interpolate(g, scale_factor=16.1 / 37., mode="bicubic", align_corners=False)
        self.positions = torch.cat((p[:, :1], q.flatten(2).transpose(1, 2)), dim=1)

    def params(self, name):
        return self.weights[name + ".weight"], self.weights[name + ".bias"]

    @torch.inference_mode()
    def tokens(self, x, explicit=False):
        w = self.weights
        b = x.shape[0]
        assert tuple(x.shape[1:]) == (3, 224, 224)
        a = F.conv2d(x, *self.params("embeddings.patch_embeddings.projection"), stride=14)
        t = torch.cat((w["embeddings.cls_token"].expand(b, -1, -1),
                       a.flatten(2).transpose(1, 2)), dim=1) + self.positions
        for layer in range(12):
            root = f"encoder.layer.{layer}."
            z = F.layer_norm(t, (384,), *self.params(root + "norm1"), eps=1e-6)
            if explicit:
                matrices = [F.linear(z, *self.params(root + "attention.attention." + j))
                            for j in ("query", "key", "value")]
                q, k, v = [j.view(b, 257, 6, 64).transpose(1, 2) for j in matrices]
                p = (q @ k.transpose(-2, -1) / 8).softmax(-1)
                a = p @ v
            else:
                q, k, v = F.linear(z, *self.qkv[layer]).reshape(b, 257, 3, 6, 64).permute(2, 0, 3, 1, 4)
                a = F.scaled_dot_product_attention(q, k, v)
            z = a.transpose(1, 2).reshape(b, 257, 384)
            t = t + w[root + "layer_scale1.lambda1"] * F.linear(z, *self.params(root + "attention.output.dense"))
            z = F.layer_norm(t, (384,), *self.params(root + "norm2"), eps=1e-6)
            z = F.gelu(F.linear(z, *self.params(root + "mlp.fc1")))
            t = t + w[root + "layer_scale2.lambda1"] * F.linear(z, *self.params(root + "mlp.fc2"))
        return F.layer_norm(t, (384,), *self.params("layernorm"), eps=1e-6)

    def descriptor(self, images):
        out = self.tokens(encode_rgb(images))
        patch = out[:, 1:]
        spatial = patch.view(len(images), 4, 4, 4, 4, 384).mean((2, 4))
        return torch.cat([out[:, :1], patch.mean(1, keepdim=True),
                          spatial.flatten(1, 2)], dim=1).numpy()
