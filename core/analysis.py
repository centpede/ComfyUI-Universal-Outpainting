"""Plan the subject pass and maintain a full-resolution protection map."""
from time import perf_counter

import numpy as np
from PIL import Image, ImageOps

from .geometry import W, H, FULL, size, fit, dim, near, edge_hits, expand, scale_box
from .images import array, pil_of, resize, canvas, outputs, from_tensor
from .masking import corners, seams, halo, ramp
from .ollama import MODELS, SPACE, EDGES, describe
from .timing import context, stamp

def analysis_inputs() -> dict:
    return {"required": {
        "image": ("IMAGE", {"tooltip": "Load one RGB photo, at least 8 pixels per side."}),
        "vision_model": (MODELS, {"tooltip": "Choose an installed local Ollama model or disable vision."}),
        "detect_white_corners": (["Detect", "Keep"], {"tooltip": "Fill uniform white corner rectangles or keep them intact."}),
        "additional_space_percent": ("INT", {
            "default": 0, "min": 0, "max": 70, "step": 1,
            "tooltip": "Percent of the canvas. Original caps each detected edge at 25%. Automatic ignores this value.",
        }),
        "aspect_ratio_tolerance_percent": ("FLOAT", {
            "default": 1.0, "min": 0.0, "max": 1.0, "step": 0.1,
            "tooltip": "Allow a small center crop instead of generation near 16:9. Zero requires an exact match.",
        }),
        "additional_instructions": ("STRING", {
            "default": "", "multiline": True,
            "tooltip": "Describe what to continue. With a bottom reservation this affects only the first pass.",
        }),
        "seam_detection": (["Automatic", "Off"], {"tooltip": "Look for narrow horizontal or vertical bands near the edges."}),
        "outpainting_mode": (MODES, {"tooltip": "Original, automatic crop estimate, full-length portrait or manual bottom space."}),
    }}


MODES = ['Original', 'Automatic', 'Full Body', 'Manual']


def build_prompts(scene, bg, cut, vision_model, reserve, outpainting_mode, additional_instructions):
    """Separate the subject instruction from background-only continuation."""
    bg = bg + ' Continuous single photograph, natural perspective, matching light and textures. Only empty surroundings at the outer edges.'
    prompt = scene + ' Continue the same scene naturally. Preserve the existing subject count. '
    if cut:
        prompt += (
            'Where the existing subject meets the frame, continue only its missing parts at '
        ) + ', '.join((EDGES[i] for i in cut)) + ' seamlessly with coherent proportions. '
    if not cut and vision_model in MODELS[:2]:
        prompt = bg + ' '
    if reserve and outpainting_mode in ('Full Body', 'Automatic'):
        prompt = (
            'Full-length photograph of the same standing person, seen from head to toe. Continue '
            'the torso and clothing seamlessly into correctly proportioned hips and full-length '
            'legs. Continue any cropped arms to natural wrists and hands. Both feet are entirely '
            'visible, resting on the same floor with contact shadows and a small strip of floor '
            'below. Maintain identity, pose, camera angle and light. '
        ) + scene + ' '
    prompt += additional_instructions
    if additional_instructions and (not reserve):
        bg += ' ' + additional_instructions
    return prompt, bg


class UniversalOutpaintAnalysis:
    CATEGORY = 'Universal Outpainting'
    FUNCTION = 'run'
    RETURN_TYPES = ('UNIVERSAL_OUTPAINT_PLAN', 'IMAGE', 'MASK', 'STRING')
    RETURN_NAMES = ('Plan', 'Image', 'Mask', 'Prompt')

    @classmethod
    def INPUT_TYPES(cls):
        return analysis_inputs()

    def run(
        self, image, vision_model, detect_white_corners, additional_space_percent,
        aspect_ratio_tolerance_percent, additional_instructions, seam_detection='Automatic',
        outpainting_mode='Original',
    ):
        """Build a full-resolution plan and the first model-grid image and mask."""
        start = perf_counter()
        vision = None
        a = from_tensor(image)
        h, w = a.shape[:2]
        if outpainting_mode not in MODES or vision_model not in MODELS:
            raise ValueError('Select a supported mode and local vision model.')
        if not 0 <= additional_space_percent <= 70 or not 0 <= aspect_ratio_tolerance_percent <= 1:
            raise ValueError('Space must be 0–70% and tolerance 0–1%.')
        if detect_white_corners not in ("Keep", "Detect") or seam_detection not in ("Automatic", "Off"):
            raise ValueError("Invalid corner or seam setting.")
        if min(w, h) < 8:
            raise ValueError('Image must be at least 8 pixels on each side.')
        pil = pil_of(a)
        holes = corners(pil) if detect_white_corners == 'Detect' else []
        delta = abs(9 * w - 16 * h) / (16 * h)
        level = 'unknown'
        reserve = 0
        edge_margin = min(25, additional_space_percent) if outpainting_mode == 'Original' else 0
        scene, bg, box, cut = ('Natural photograph.', 'Matching surroundings and textures.', [0] * 4, [])

        def vision_call(body):
            nonlocal scene, bg, box, cut, level, vision
            if vision_model in MODELS[:2]:
                vstart = perf_counter()
                if body:
                    scene, bg, box, cut, level = describe(pil, vision_model, True)
                else:
                    scene, bg, box, cut = describe(pil, vision_model)
                vision = stamp(vstart)

        if outpainting_mode == 'Automatic':
            vision_call(True)
            if level in SPACE and (3 in cut or box[3] >= 975):
                reserve = SPACE[level]
        elif outpainting_mode == 'Full Body':
            if not additional_space_percent:
                vision_call(True)
            reserve = additional_space_percent or SPACE.get(level, 50)
        elif outpainting_mode == 'Manual':
            reserve = additional_space_percent
        # Near-target images can bypass the entire diffusion branch.
        direct = delta <= aspect_ratio_tolerance_percent / 100 + 1e-10 and (not holes) and (not reserve) and (not edge_margin)
        if direct:
            exact = 9 * w == 16 * h
            scaled = resize(a, (W, H)) if exact else array(
                ImageOps.fit(pil, (W, H), method=Image.Resampling.LANCZOS)
            )
            label = 'Exact 16:9' if exact else 'Center crop (deviation %.3f %%)' % (100 * delta)
            plan = dict(base=scaled, keep=np.ones((H, W), np.float32), r=FULL, n=FULL,
                skip=True, subject=None, bg='', info=[f'Input {w} x {h}', label, outpainting_mode + ' / ' + level],
                timings={'Vision including load': vision, 'Preparation': (context(), perf_counter() - start - (vision[1] if vision else 0))},
                prompts=[], masks=[])
            return (plan, *outputs(np.zeros((16, 16, 3), np.float32), np.zeros((16, 16), np.float32), ''))
        if vision is None:
            vision_call(False)
        reported = cut[:]
        inferred = edge_hits(box, cut, w, h, edge_margin)
        cut = sorted(cut + inferred)
        lines = seams(pil) if seam_detection == 'Automatic' else []
        if reserve:
            cut = sorted(set(cut + [3]))
            x, _, u, v = fit(w, h, box, [3], reserve)
            height = min(H - round(H * reserve / 100), max(1, round(W * h / w)))
            r = (x, 0, u, height)
            n = (max(0, x - 160), 0, min(W, u + 160), H)
        else:
            r = fit(w, h, box, cut, edge_margin)
            n = near(r, cut)
        base = resize(a, size(r))
        photo = canvas(base, r, FULL)
        keep = ramp(r, FULL, min(42, min(size(r)) * 0.12))
        gap = np.zeros((H, W), np.float32)
        subject = scale_box(box, (0, 0, 1000, 1000), r) if any(box) else None
        defects = np.zeros_like(gap)
        shield = halo(subject, 10, 21) if subject else 0
        for axis, k in lines:
            if axis == 0:
                pos = r[1] + round(k * size(r)[1] / h)
                band = (r[0], pos - 4, r[2], pos + 4)
            else:
                pos = r[0] + round(k * size(r)[0] / w)
                band = (pos - 4, r[1], pos + 4, r[3])
            np.maximum(defects, halo(band, 10, 30) * (1 - shield), out=defects)
        keep *= 1 - defects
        for q in holes:
            hole = scale_box(q, (0, 0, w, h), r)
            missing = np.maximum(halo(hole, 44, 108) * (1 - shield), halo(hole, 5, 12))
            gap = np.maximum(gap, halo(hole, 80, 150))
            np.maximum(defects, missing, out=defects)
            keep *= 1 - missing
            x, y, u, v = expand(hole, 3)
            photo[max(0, y):v, max(0, x):u] = 0.5
        prompt, bg = build_prompts(
            scene, bg, cut, vision_model, reserve, outpainting_mode, additional_instructions
        )
        plan = dict(base=photo, keep=keep, r=r, n=n, skip=r == FULL and (not holes),
            subject=subject, bg=bg, gap=gap, defects=defects)
        if reserve:
            # Protect the generated lower body in subsequent passes.
            plan['lower'] = (r[0] - 48, max(0, r[3] - 75), r[2] + 48, H)
        x, y, u, v = n
        work = photo[y:v, x:u]
        mask = keep[y:v, x:u]
        s = dim(n)
        f = min(s[0] / (u - x), s[1] / (v - y))
        ww, hh = (max(1, round((u - x) * f)), max(1, round((v - y) * f)))
        plan['crop'] = (ww, hh)
        first = canvas(resize(work, (ww, hh)), (0, 0, ww, hh), (0, 0, *s))
        hard = np.ones(s[::-1], np.float32)
        # One means regenerate. Padding lies outside the decoded crop.
        hard[:hh, :ww] = np.asarray(Image.fromarray(mask).resize((ww, hh), Image.Resampling.BILINEAR)) < 0.65

        def sides(items):
            return ', '.join((EDGES[i] for i in items)) or '-'
        locations = ', '.join((('y' if axis == 0 else 'x') + '=' + str(k) for axis, k in lines)) or '-'
        plan.update(info=[f'Input {w} x {h}   |   {vision_model}   |   Pass 1 {s[0]} x {s[1]}',
            f'{outpainting_mode}   |   Crop level {level}   |   Bottom space {H - r[3]} px   |   Pass 1 {n}',
            f'Photo {r}   |   Subject {subject}', f'Corners {holes}', f'Model cuts {sides(reported)}   |   Inferred edges {sides(inferred)}',
            f'Seam detection {seam_detection}   |   Source candidates {locations}'], timings={'Vision including load': vision,
            'Preparation': (context(), perf_counter() - start - (vision[1] if vision else 0))},
            prompts=[prompt], masks=[hard])
        return (plan, *outputs(first, hard, prompt))
