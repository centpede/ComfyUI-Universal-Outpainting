# What leaves the process?

**No Vision** makes no network request from this extension. With local vision enabled, the extension sends a PNG thumbnail up to 1024 pixels per side, a fixed instruction and a response schema directly to `http://127.0.0.1:11434/api/chat`. No remote endpoint, proxy selection, redirect handling, automatic download or telemetry is built in. Use trusted local Ollama tags. The extension cannot control other software on the machine.

Responses are size limited and checked for fields, normalized integer coordinates, allowed edges, crop level and text. Descriptions condition local generation as text. No model output is executed. The request uses `keep_alive=0` to request unloading after inference. This does not clear server logs.

**Save Diagnostic Report** is off by default. Enabling it writes a new UTF-8 text file to the configured ComfyUI output directory under `UniversalOutpainting/Diagnostics/` each time the diagnostics node runs. It includes scene descriptions, prompts, framing and times. Delete these files manually when no longer needed. Disabling the switch leaves previous reports untouched.

The diagnostic image still displays prompts. ComfyUI can store input copies, temporary previews, execution history and workflow metadata in output PNGs. Review these and any local service logs before sharing. Other extensions and the server's network configuration are outside this project.
