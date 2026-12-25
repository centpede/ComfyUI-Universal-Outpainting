# Framing and controls

Load one RGB photo at least 8 pixels wide and high. The graph works on one frame at a time. A portrait usually needs side extensions. A panorama usually needs vertical space. Coordinates in the report refer to the final 1920 × 1080 canvas unless labeled as source candidates.

## Choose the framing first

| Outpainting Mode | Behavior |
| --- | --- |
| Original (default) | Fit the complete photograph. Additional space applies to each detected cut edge, capped at 25% per edge. Without a detected cut it adds no margin. |
| Automatic | Ignore the slider. Ask vision for the bottom crop level. Only reserve space for a known crop at the bottom edge. No Vision gives ordinary fit. |
| Full Body | Reserve the slider value below the photo. At zero, use the estimated crop level or 50% when unavailable, even for a complete subject. Best for one standing person with a visible head. |
| Manual | Reserve the slider percentage below the image without a full-length portrait instruction. Zero adds nothing. Use for objects or foreground. |

Crop estimates reserve head 70%, chest 62%, waist 50%, hips 43%, thigh 35%, knee 27%, calf 17%, ankle 9% or clipped feet 6%. Bottom reservations align the original at the top. Wide images may leave more room below. The first pass gets lateral context and the entire bottom area. Later passes guard the completed area.

## Analysis controls

| Input | Default | Effect |
| --- | --- | --- |
| Image | Empty | Select a local image in Load Image. |
| Vision Model | qwen3.5:4b | Local 4B or 9B estimates the scene and subject. No Vision uses generic text and geometric framing without subject bounds. |
| Detect White Corners | Detect | Look for uniform, bright, axis-aligned corner rectangles with abrupt edges. Choose Keep for intentional white graphics. |
| Additional Space (%) | 0 | Integer 0–70. Interpretation depends on mode. |
| Aspect Ratio Tolerance (%) | 1.0 | 0–1 in 0.1 steps. If the relative ratio error is within tolerance and no hole or margin intervenes, scale exactly or center-crop to fit. Set zero to avoid near-ratio cropping. |
| Additional Instructions | Empty | Append text to the first prompt. It also reaches the environment and repair prompts unless bottom space is reserved. |
| Seam Detection | Automatic | Look for narrow horizontal or vertical contrast bands near the borders. Off disables source scanning. Generated joins still get a repair mask. |
| Save Diagnostic Report (09) | Off | Write a local text report containing descriptions and prompts. See [privacy](PRIVACY.md). |

The direct path skips seam scanning and all diffusion. Automatic can still need vision to decide whether to reserve room. On generated paths a subject touching a frame edge can augment the reported cuts. A box is an estimate, not pixel-level segmentation.

## Sampling and outputs

The supplied timed samplers use fixed seeds **537155**, **882572**, **340267** in pass order. Keep seed control on fixed to repeat a run. Each sampler runs 8 steps with CFG 1, `res_multistep`, `simple` scheduling and denoise 1 / 1 / 0.55. The seed initializes noise, steps set iteration count, CFG controls conditioning, sampler and scheduler choose the update rule and noise schedule, and denoise controls how much to regenerate. Shift is 3. Control strength is 1 from 0 to 1. Model, image and runtime changes can affect repeatability.

Results use `output/UniversalOutpainting/Result_16x9` as the filename prefix. The preview shows hard sampler masks. White is generated and black is protected. The final blend uses softer weights. Read **skipped** as unused, **Cached** as a measurement from another prompt ID and **last measurement** as unknown cache status. Vision time includes request preparation and model load. Sampler times exclude CLIP, VAE and saving. These are individual measurements, not total wall time.
