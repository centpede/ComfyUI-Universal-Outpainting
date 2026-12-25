# Installation

Use a working ComfyUI installation with its own PyTorch build and the built-in Z-Image Fun ControlNet, Model Patch Loader and AuraFlow sampling nodes. Use Python 3.10+ subject to the host's requirements.

## Git

From the ComfyUI root, run the following commands.

```sh
cd custom_nodes
git clone https://github.com/centpede/ComfyUI-Universal-Outpainting.git
```

## ZIP

Extract the archive, rename its top-level project folder to `ComfyUI-Universal-Outpainting` and place it under `custom_nodes`. Check for `custom_nodes/ComfyUI-Universal-Outpainting/__init__.py` next to the `core` folder. Avoid duplicate or nested installations.

## Activation

Use the Python executable that starts ComfyUI. From the project folder run `python -c "import torch, numpy, PIL"`. If NumPy or Pillow is missing, use `python -m pip install -r requirements.txt` in that same environment. Keep your existing PyTorch build.

1. Place the [required weights](MODELS.md) in their model folders.
2. Optional vision uses Ollama with image and structured output support. Manually pull one local tag using `ollama pull qwen3.5:4b` or `ollama pull qwen3.5:9b`. Check with `ollama list`. If needed, start the app or run `ollama serve`. Initial downloads need network access.
3. If starting with `--disable-all-custom-nodes`, append the actual folder name to the existing `--whitelist-custom-nodes` list. Keep all other entries. Restart ComfyUI and refresh the browser.
4. Look for **Universal Outpainting**. Drag the JSON from `workflows` into ComfyUI. Select an image and check each loader. Choose **No Vision** to work without Ollama.

To uninstall, stop ComfyUI, remove this extension folder and its allowlist entry, then restart. Models may be shared.
