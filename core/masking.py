"""Detect rectangular damage and narrow seams. Keep weights are the inverse of sampler masks."""
import numpy as np
from PIL import Image

from .geometry import W, H, size


def corners(pil):
    """Find bright uniform rectangles with sharp edges on both inner sides."""
    a = np.asarray(pil)
    h, w = a.shape[:2]
    if min(w, h) < 96:
        return []
    white = a.min(2) >= 246
    found = []
    for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        b = white[::dy, ::dx]
        x = int(np.argmin(b[5]))
        y = int(np.argmin(b[:, 5]))
        if not (16 <= x <= 0.42 * w and 16 <= y <= 0.42 * h):
            continue
        if b[:y - 3, :x - 3].mean() < 0.997:
            continue
        if max(b[:y - 3, x + 2:x + 6].mean(), b[y + 2:y + 6, :x - 3].mean()) > 0.025:
            continue
        if a[::dy, ::dx][:y - 3, :x - 3].std() > 3.2:
            continue
        found.append((0 if dx == 1 else w - x, 0 if dy == 1 else h - y, x if dx == 1 else w,
            y if dy == 1 else h))
    return found


def ramp(r, outer, fade):
    """Return a smooth keep weight with fades only on internal boundaries."""
    w, h = size(outer)
    x = np.arange(w) + outer[0] + 0.5
    y = np.arange(h) + outer[1] + 0.5
    mask = np.ones((h, w), np.float32)
    for i, v in enumerate((x[None, :], y[:, None], x[None, :], y[:, None])):
        if r[i] == outer[i]:
            continue
        dist = (v - r[i]) * (1 if i < 2 else -1)
        np.minimum(mask, np.clip(dist / max(fade, 0.01), 0, 1), out=mask)
    return mask * mask * (3 - 2 * mask)


def seams(pil):
    """Return (axis, position) candidates outside the central half of each axis."""
    gray = np.asarray(pil.convert('L'))
    found = []
    for axis, a in enumerate((gray, gray.T)):
        h, w = a.shape
        if min(h, w) < 128:
            continue
        # Look for pairs of opposing, coherent gradients near the borders.
        d = np.diff(a[:, np.linspace(0, w - 1, min(w, 640), dtype=int)].astype(np.float32), axis=0)
        d = np.clip(d, -12, 12)
        avg = d.mean(1)
        strength = np.abs(d).mean(1)
        floor = np.convolve(strength, np.r_[np.ones(10), np.zeros(13), np.ones(10)] / 20, 'same')
        parts = np.stack([s.mean(1) for s in np.array_split(d, 10, axis=1)], 1)
        coherent = (parts * np.sign(avg[:, None]) > 1).sum(1) >= 8
        peaks = np.flatnonzero(coherent & (abs(avg) > 1.7) & (abs(avg) > 1.65 * floor))
        pairs = []
        for i in peaks:
            if not 0.03 * h < i < 0.97 * h or 0.25 * h < i < 0.75 * h:
                continue
            for j in peaks[(peaks > i) & (peaks <= i + 5)]:
                if avg[i] * avg[j] >= 0 or max(abs(avg[i]), abs(avg[j])) < 2.5:
                    continue
                if max(abs(avg[i]), abs(avg[j])) > 10:
                    continue
                if not pairs or i - pairs[-1] > 12:
                    pairs.append(int((i + j) // 2 + 1))
        if len(pairs) <= 2:
            found.extend(((axis, k) for k in pairs))
    return found


def halo(rect, inner, outer):
    """Interpolate smoothly between two distances from the rectangle."""
    x, y, u, v = rect
    a = np.arange(W, dtype=np.float32)[None, :] + 0.5
    b = np.arange(H, dtype=np.float32)[:, None] + 0.5
    dist = np.hypot(np.maximum(0, np.maximum(x - a, a - u)), np.maximum(0, np.maximum(y - b, b - v)))
    t = np.clip((outer - dist) / (outer - inner), 0, 1)
    return t * t * (3 - 2 * t)


def resize_mask(mask):
    return np.array(Image.fromarray(mask).resize((1280, 720), Image.Resampling.NEAREST))
