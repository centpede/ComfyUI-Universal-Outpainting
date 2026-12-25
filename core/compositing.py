"""Build lazy follow-up passes and restore the protected original pixels."""
from time import perf_counter

import numpy as np

from .geometry import W, H, FULL, size, expand
from .images import resize, from_tensor, to_tensor, canvas, outputs, blend
from .masking import ramp, resize_mask
from .timing import stamp


class UniversalOutpaintEnvironment:
    CATEGORY = 'Universal Outpainting'
    FUNCTION = 'run'
    RETURN_TYPES = ('UNIVERSAL_OUTPAINT_WIDE', 'IMAGE', 'MASK', 'STRING')
    RETURN_NAMES = ('Plan', 'Image', 'Mask', 'Prompt')

    @classmethod
    def INPUT_TYPES(cls):
        return {'required': {'plan': ('UNIVERSAL_OUTPAINT_PLAN',), 'first': ('IMAGE',), 'timing': ('UNIVERSAL_OUTPAINT_TIME',)}}

    def run(self, plan, first, timing):
        start = perf_counter()
        n = plan['n']
        x, y, u, v = n
        ww, hh = plan['crop']
        decoded = resize(from_tensor(first)[:hh, :ww], size(n))
        orig = plan['base']
        keep = plan['keep']
        core = blend(decoded, orig[y:v, x:u], keep[y:v, x:u])
        mid = canvas(core, n, FULL)
        # Keep the raw pass so the final merge applies the original only once.
        raw = canvas(decoded, n, FULL)
        fade = min(72, min(size(n)) * 0.15)
        alpha = ramp(n, FULL, fade)
        hard = resize_mask((alpha < 0.72).astype(np.float32))
        result = outputs(resize(mid, (1280, 720)), hard, plan['bg'])
        timings = {**plan['timings'], 'Sampler 1': timing, 'Environment setup': stamp(start)}
        return (dict(plan, mid=mid, raw=raw, alpha=alpha, timings=timings, mask2=hard), *result)


class UniversalOutpaintSeamCorrection:
    CATEGORY = 'Universal Outpainting'
    FUNCTION = 'run'
    RETURN_TYPES = ('UNIVERSAL_OUTPAINT_JOIN', 'IMAGE', 'MASK', 'STRING')
    RETURN_NAMES = ('Plan', 'Image', 'Mask', 'Prompt')

    @classmethod
    def INPUT_TYPES(cls):
        return {'required': {'wide': ('UNIVERSAL_OUTPAINT_WIDE',), 'outer': ('IMAGE',
            {'lazy': True}), 'timing': ('UNIVERSAL_OUTPAINT_TIME', {'lazy': True})}}

    def check_lazy_status(self, wide, outer=None, timing=None):
        return [k for k, v in [('outer', outer), ('timing', timing)] if wide['n'] != FULL and v is None]

    def run(self, wide, outer=None, timing=None):
        start = perf_counter()
        mid = wide['mid']
        n = wide['n']
        raw = wide['raw']
        if n != FULL:
            outer_img = resize(from_tensor(outer), (W, H))
            mid = blend(outer_img, mid, wide['alpha'])
            raw = blend(outer_img, raw, wide['alpha'])
        repair = np.zeros((H, W), np.float32)
        for rect in (n, wide['r']):
            for i, k in enumerate(rect):
                if k == FULL[i]:
                    continue
                ax = np.arange(W)[None, :] if i % 2 == 0 else np.arange(H)[:, None]
                np.maximum(repair, np.clip((102 - abs(ax - k)) / 60, 0, 1), out=repair)
        repair = np.maximum(repair, wide['gap'])
        # Exclude intact pixels before adding explicit defect repairs.
        repair[wide['keep'] >= 0.9999] = 0
        if wide['subject']:
            protection = ramp(expand(wide['subject'], 64), FULL, 36)
            repair *= 1 - protection
        if 'lower' in wide:
            repair *= 1 - ramp(wide['lower'], FULL, 36)
        np.maximum(repair, wide['defects'], out=repair)
        hard = resize_mask((repair > 0.025).astype(np.float32))
        result = outputs(resize(mid, (1280, 720)), hard, wide['bg'])
        timings = {**wide['timings'], 'Sampler 2': timing, 'Seam mask': stamp(start)}
        return (dict(mid=raw, repair=repair, skip=hard.sum() < 80, timings=timings,
            masks=[wide['masks'][0], wide['mask2'] if n != FULL else None, hard]), *result)


class UniversalOutpaintComposite:
    CATEGORY = 'Universal Outpainting'
    FUNCTION = 'run'
    RETURN_TYPES = ('IMAGE', 'UNIVERSAL_OUTPAINT_INFO')
    RETURN_NAMES = ('IMAGE', 'Diagnostics')

    @classmethod
    def INPUT_TYPES(cls):
        return {'required': {'plan': ('UNIVERSAL_OUTPAINT_PLAN',), 'joined': ('UNIVERSAL_OUTPAINT_JOIN',
            {'lazy': True}), 'fixed': ('IMAGE', {'lazy': True}), 'timing': ('UNIVERSAL_OUTPAINT_TIME',
            {'lazy': True})}}

    def check_lazy_status(self, plan, joined=None, fixed=None, timing=None):
        if plan['skip']:
            return []
        if joined is None:
            return ['joined']
        return [k for k, v in [('fixed', fixed), ('timing', timing)] if not joined['skip'] and v is None]

    def run(self, plan, joined=None, fixed=None, timing=None):
        start = perf_counter()
        timings = plan['timings'].copy()
        masks = []
        prompts = []
        if plan['skip']:
            out = plan['base']
        else:
            out = joined['mid']
            timings = joined['timings'].copy()
            timings['Sampler 3'] = timing
            if not joined['skip']:
                out = blend(out, resize(from_tensor(fixed), (W, H)), joined['repair'])
            out = blend(out, plan['base'], plan['keep'])
            masks = joined['masks'][:]
            if joined['skip']:
                masks[-1] = None
            prompts = [plan['prompts'][0], plan['bg'] if any((m is not None for m in masks[1:])) else '']
            protected = plan['keep'] == 1
            out[protected] = plan['base'][protected]
        final = to_tensor(out.clip(0, 1))
        timings['Final composite'] = stamp(start)
        return (final, dict(info=plan['info'], timings=timings, prompts=prompts, masks=masks))
