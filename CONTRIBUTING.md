# Contributing

Run `python -B -m unittest discover -s tests -v` from this folder in an environment with PyTorch, NumPy and Pillow. The CPU suite uses synthetic images, a sampler stub and mocked HTTP. It does not download weights.

For host checks, load the graph in an isolated ComfyUI installation. Confirm six registrations, run the direct 16:9 case and a non-square extension, and compare masks at fixed seeds. Report host version, device, mode, dimensions, settings and the smallest reproducible example. Distinguish real renders from simulated runs.

Keep model tags local, preserve workflow IDs and test every connection when changing sockets. Explain any changes to crops, thresholds, masks or prompts. Do not submit weights, local paths, secrets, personal photos, generated logs or PNGs with private metadata. Provide distribution rights for any proposed examples.

For a real registration test run `python -B tests/check_host.py "<ComfyUI root>"` with the host interpreter in a fresh process. Optionally add `--peer "<trusted custom node directory>"` to detect collisions with another image extension. This imports both packages, so use only trusted local code. Omit the peer argument for a standalone test.
