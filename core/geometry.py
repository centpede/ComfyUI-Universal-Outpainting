"""Final-canvas coordinates with exclusive right and bottom edges."""
import math

import numpy as np


W, H = (1920, 1080)
FULL = (0, 0, W, H)


Rect = tuple[int, int, int, int]


def size(r: Rect) -> tuple[int, int]:
    return (r[2] - r[0], r[3] - r[1])


def scale_box(r: Rect, src: Rect, dst: Rect) -> Rect:
    """Map a rectangle between coordinate frames using nearest pixel boundaries."""
    width, height = size(src)
    new_width, new_height = size(dst)
    factors = (new_width / width, new_height / height)
    return tuple(
        round(dst[i % 2] + (value - src[i % 2]) * factors[i % 2])
        for i, value in enumerate(r)
    )


def expand(r, n):
    return (r[0] - n, r[1] - n, r[2] + n, r[3] + n)


def fit(w: int, h: int, box, cut, extra: int) -> Rect:
    """Scale uniformly, then bias placement towards the estimated subject center."""
    # Margins are measured on the final canvas, before uniform scaling.
    margins = [round(extra * (W if i % 2 == 0 else H) / 100) if i in cut else 0 for i in range(4)]
    left, top, right, bottom = margins
    ratio = min((W - left - right) / w, (H - top - bottom) / h)
    width = max(1, round(w * ratio))
    height = max(1, round(h * ratio))
    out = []
    for i, extent in enumerate([width, height]):
        space = [W, H][i] - extent
        mid = (box[i] + box[i + 2]) / 2000 if any(box) else 0.5
        correction = np.clip(extent * (0.5 - mid), -0.28 * space, 0.28 * space)
        if i in cut and i + 2 not in cut:
            correction = max(correction, 0.12 * space)
        if i + 2 in cut and i not in cut:
            correction = min(correction, -0.12 * space)
        out.append(int(np.clip(round(space / 2 + correction), margins[i], space - margins[i + 2])))
    x, y = out
    return (x, y, x + width, y + height)


def near(rect: Rect, cut) -> Rect:
    """Grow a local pass around the photo, absorbing very small remaining gaps."""
    z = []
    for i, k in enumerate(rect):
        free = abs(k - FULL[i])
        amt = min(free, (288 if i % 2 == 0 else 224) if i in cut or not cut else 96)
        if free - amt < 80:
            amt = free
        z.append(k + amt * (-1 if i < 2 else 1))
    return tuple(z)


def dim(r: Rect) -> tuple[int, int]:
    """Bound work area before padding to a 16-pixel model grid."""
    w, h = size(r)
    f = min(1, math.sqrt(1152000 / (w * h)))
    return tuple((max(256, 16 * math.ceil(n * f / 16)) for n in (w, h)))


def edge_hits(box, cut, w, h, extra):
    if not any(box) or (box[2] - box[0]) * (box[3] - box[1]) > 920000:
        return []
    distances = (box[0], box[1], 1000 - box[2], 1000 - box[3])
    return [
        i for i, distance in enumerate(distances)
        if distance <= 5 and i not in cut
        and (extra or (9 * w < 16 * h if i % 2 == 0 else 9 * w > 16 * h))
    ]
