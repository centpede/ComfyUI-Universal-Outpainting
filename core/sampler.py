"""Use the host sampler unchanged and expose its elapsed time."""
from time import perf_counter

from nodes import KSampler
from .timing import stamp


class UniversalOutpaintSampler(KSampler):
    CATEGORY = 'Universal Outpainting'
    RETURN_TYPES = ('LATENT', 'UNIVERSAL_OUTPAINT_TIME')
    RETURN_NAMES = ('LATENT', 'Timing')
    FUNCTION = 'timed'

    def timed(self, **kwargs):
        start = perf_counter()
        result = super().sample(**kwargs)
        return (result[0], stamp(start))
