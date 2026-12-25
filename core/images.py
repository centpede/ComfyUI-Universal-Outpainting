"""Convert single ComfyUI images and blend floating point RGB arrays."""
import numpy as np
from PIL import Image

from .geometry import size


def array(pil):
    return np.asarray(pil, dtype=np.float32) / 255.0


def pil_of(x):
    return Image.fromarray(np.rint(np.clip(x, 0, 1) * 255).astype('uint8'))


def resize(a, s):
    if a.shape[:2] == (s[1], s[0]):
        return a
    return array(pil_of(a).resize(s, Image.Resampling.LANCZOS))


def canvas(a, rect, outer):
    w, h = size(outer)
    x, y = (rect[0] - outer[0], rect[1] - outer[1])
    o = np.full((h, w, 3), 0.5, np.float32)
    o[y:y + len(a), x:x + a.shape[1]] = a
    return o


def blend(orig, new, mask):
    return orig + (new - orig) * mask[:, :, None]


def to_tensor(a):
    import torch
    return torch.from_numpy(np.ascontiguousarray(a[None])).float()


def from_tensor(t):
    if t.ndim != 4 or t.shape[0] != 1 or t.shape[-1] < 3:
        raise ValueError('Expected one RGB image.')
    return t[0, :, :, :3].detach().cpu().float().numpy()


def outputs(image, mask, prompt):
    return (to_tensor(image), to_tensor(mask), prompt)
