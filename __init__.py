"""Universal Outpainting for ComfyUI."""

from .core.analysis import UniversalOutpaintAnalysis
from .core.compositing import UniversalOutpaintEnvironment
from .core.compositing import UniversalOutpaintSeamCorrection
from .core.compositing import UniversalOutpaintComposite
from .core.diagnostics import UniversalOutpaintDiagnostics
from .core.sampler import UniversalOutpaintSampler

__version__ = "1.0.0"

NODE_CLASS_MAPPINGS = {
    "UniversalOutpaintAnalysis": UniversalOutpaintAnalysis,
    "UniversalOutpaintEnvironment": UniversalOutpaintEnvironment,
    "UniversalOutpaintSeamCorrection": UniversalOutpaintSeamCorrection,
    "UniversalOutpaintComposite": UniversalOutpaintComposite,
    "UniversalOutpaintDiagnostics": UniversalOutpaintDiagnostics,
    "UniversalOutpaintSampler": UniversalOutpaintSampler,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "UniversalOutpaintAnalysis": "Universal Outpainting | Image Analysis",
    "UniversalOutpaintEnvironment": "Universal Outpainting | Environment Extension",
    "UniversalOutpaintSeamCorrection": "Universal Outpainting | Seam Correction",
    "UniversalOutpaintComposite": "Universal Outpainting | Original Detail Restoration",
    "UniversalOutpaintDiagnostics": "Universal Outpainting | Diagnostics",
    "UniversalOutpaintSampler": "Universal Outpainting | Timed KSampler",
}
