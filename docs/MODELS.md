# Model files

Paths are relative to ComfyUI. Place weights in the listed directories or reselect them in the loaders when using configured model paths. The first four are required for the supplied graph, including host validation before lazy execution.

| File or tag | Role | Location | Source and declared license |
| --- | --- | --- | --- |
| `z_image_turbo_bf16.safetensors` | Required diffusion weights | `models/diffusion_models/` | [Comfy-Org diffusion models](https://huggingface.co/Comfy-Org/z_image_turbo/tree/main/split_files/diffusion_models) · Apache-2.0 |
| `qwen_3_4b.safetensors` | Required CLIPLoader text encoder, type `lumina2` | `models/text_encoders/` | [Comfy-Org text encoders](https://huggingface.co/Comfy-Org/z_image_turbo/tree/main/split_files/text_encoders) · Apache-2.0 |
| `ae.safetensors` | Required image/latent autoencoder | `models/vae/` | [Comfy-Org VAE](https://huggingface.co/Comfy-Org/z_image_turbo/tree/main/split_files/vae) · Apache-2.0 |
| `Z-Image-Turbo-Fun-Controlnet-Union-2.1-lite-2601-8steps.safetensors` | Required masked image guidance | `models/model_patches/` | [Alibaba PAI Union 2.1 Lite](https://huggingface.co/alibaba-pai/Z-Image-Turbo-Fun-Controlnet-Union-2.1/blob/main/Z-Image-Turbo-Fun-Controlnet-Union-2.1-lite-2601-8steps.safetensors) · Apache-2.0 |
| `qwen3.5:4b` | Optional vision, default | Local Ollama store | [Ollama 4B](https://ollama.com/library/qwen3.5:4b) · Apache-2.0 |
| `qwen3.5:9b` | Optional alternative | Local Ollama store | [Ollama 9B](https://ollama.com/library/qwen3.5:9b) · Apache-2.0 |

License labels reflect publisher repositories and tag pages, including the [Comfy-Org model card](https://huggingface.co/Comfy-Org/z_image_turbo). They cannot establish the provenance of a same-named local file. Check the selected revision before redistribution. No weights are included. The text encoder is required even with **No Vision**.
