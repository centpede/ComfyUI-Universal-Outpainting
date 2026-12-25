# ComfyUI-Universal-Outpainting

**1.0.0 · 1920 × 1080 · Six custom nodes · GPL-3.0-only**

Intelligent, fully local 16:9 outpainting for ComfyUI with automatic scene analysis, subject completion, original detail preservation and seamless background extension.

[Deutsch](docs/README_DE.md) · [Installation](docs/INSTALLATION.md) · [Models](docs/MODELS.md) · [Controls](docs/USAGE.md) · [Privacy](docs/PRIVACY.md) · [Troubleshooting](docs/TROUBLESHOOTING.md)

## From portrait to widescreen

![A cropped portrait of a dog on a bed beside the expanded scene showing both front paws, the tail and the rest of the bed.](examples/dog/comparison.webp)

[Before · Original photo](examples/dog/before.webp) · [After · AI-expanded 16:9 image](examples/dog/after.webp)

Use a vertical photograph in a landscape frame, add sky and ground to a panorama, or leave room below a cropped portrait. The workflow fits the source proportionally, generates missing areas and restores protected pixels from the scaled photo.

## First run

1. Install this folder under `ComfyUI/custom_nodes/`. Use a build with **ModelPatchLoader**, **ZImageFunControlnet** and **ModelSamplingAuraFlow**. Install the [four model files](docs/MODELS.md) before queuing the supplied graph.
2. Restart ComfyUI and drop [Universal_Outpainting_16x9.json](workflows/Universal_Outpainting_16x9.json) on the canvas.
3. Select one photo in **01**. Try a square image so you can see both side extensions.
4. In **02**, select **No Vision** for a first run without Ollama. Alternatively, install the default local model with `ollama pull qwen3.5:4b` and start the local service.
5. Keep **Original**, add a short instruction such as *Continue the stone path into the trees with soft morning shadows*, then click **Run**. Check **08** for the saved frame and **09** for masks and timing.

## Inside the workflow

| Stage | What happens |
| --- | --- |
| 01–03 · Input and analysis | Inspect corners and framing. Optional local vision estimates subject bounds, cuts, scene and background. Prepare the diffusion model, text encoder, VAE and control patch. |
| 04 · Subject completion | Generate the area immediately around the source. With bottom space reserved, include the entire floor in this pass. |
| 05 · Environment | Extend the surrounding scene when the first pass does not cover the frame. |
| 06 · Seam correction | Repair narrow transition bands while guarding the estimated subject and lower body. |
| 07–09 · Restore and inspect | Blend with soft masks, restore fully protected scaled pixels exactly, save the image and preview the three sampler masks. |

Use **Original** to preserve framing, **Automatic** for a vision-based crop estimate, **Full Body** for standing portraits or **Manual** to control bottom space. Near-16:9 images can bypass generation. [Mode details and examples](docs/USAGE.md) explain when this happens.

## Requirements and limits

Use ComfyUI with Python 3.10+, PyTorch, NumPy and Pillow. The host may require a newer Python. Memory needs depend on precision and offloading. Earlier development used Windows 11, an NVIDIA RTX 4000 Ada Generation Laptop GPU with 12 GB VRAM and 64 GB RAM. This is a reference configuration only. Linux paths are supported by design and await practical verification.

The model invents missing content. It cannot recover unseen details exactly. Anatomy, lettering, subject detection and transitions can fail. Inspect hands, feet, horizons, signs and straight lines at full resolution. Try the [example recipes](examples/README.md).

## Privacy and licensing

No telemetry, bundled weights or automatic installs. Vision sends a thumbnail only to local Ollama. Text reports are off by default. Previews, saved PNG metadata and host history can still disclose information. [Review before sharing](docs/PRIVACY.md).

Code is licensed under [GPL-3.0-only](LICENSE). See [third-party notices](THIRD_PARTY_NOTICES.md), [contributing](CONTRIBUTING.md) and [changes](CHANGELOG.md).
