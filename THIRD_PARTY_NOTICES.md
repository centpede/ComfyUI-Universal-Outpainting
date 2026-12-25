# Third-party components

This repository contains the custom extension and workflow. It ships no host code, checkpoints, fonts or model service. The timed sampler calls the host KSampler by inheritance. The graph references built-in loaders, encoders, control, mask, sampling and output nodes. Runtime dependencies retain their own terms.

- [ComfyUI](https://github.com/Comfy-Org/ComfyUI) supplies the host API and sampler. See its [GNU GPL license](https://github.com/Comfy-Org/ComfyUI/blob/master/LICENSE).
- [NumPy](https://numpy.org/doc/stable/license.html) supplies array operations. [Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) supplies image processing and system font lookup.
- [PyTorch](https://github.com/pytorch/pytorch/blob/main/LICENSE) supplies the host tensors.
- [Ollama](https://github.com/ollama/ollama/blob/main/LICENSE) is an optional separate local service.
- [Model sources and terms](docs/MODELS.md) apply to separately acquired weights. The project's GPL-3.0-only license does not relicense those weights.

Review the license and notices shipped with each specific dependency build if redistributing a combined environment.
