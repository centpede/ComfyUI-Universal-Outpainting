# Troubleshooting

| Symptom | Check |
| --- | --- |
| Red or missing custom nodes | Check the folder depth, startup import log and allowlist. Restart and refresh. Use the supplied workflow with the matching node IDs. |
| Missing built-in nodes | Verify that the host includes ModelPatchLoader, ZImageFunControlnet and ModelSamplingAuraFlow. |
| Loader rejects a value | Compare case, folder and model variant against [Models](MODELS.md). Restart and reselect every affected loader. All four must validate even on a direct pass. |
| No input selected | Choose a single local photo in 01 before Run. |
| Connection refused, timeout or HTTP 404 | Check the loopback service and `ollama list`. Choose an installed local tag or No Vision. |
| Invalid response | Confirm structured image support. Try a smaller scene or switch to No Vision. The node stops instead of silently accepting bad geometry. |
| Out of memory | Close unused workloads, choose No Vision and use the host's memory-saving options. Avoid launching simultaneous generations. |
| No visible expansion | Check ratio tolerance, mode and detected edges. Try Manual with 15% for a visible bottom margin. Cached outputs may be reused. |
| Unexpected changes in white details | Choose Keep. Switch seam detection Off if natural stripes are misclassified. |
| Duplicate limbs, lettering or objects | Review the crop estimate. Use Manual, simplify instructions, change the first seed and inspect at full size. |
| A join remains visible | Check the mask preview and try another environment or repair seed. The detector cannot find every seam. |
| No report | Enable the switch on Diagnostics, keep Preview connected and check output permissions. |
