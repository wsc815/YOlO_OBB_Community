# YOLOv13-OBB Adaptation (Baseline Draft)

This repository is a research adaptation workspace based on the original YOLOv13 codebase.
The current stage is a **baseline snapshot before OBB adaptation**.

## Project Goal

- Build a reproducible baseline from original YOLOv13.
- Incrementally adapt YOLOv13 for oriented bounding box (OBB) detection.
- Keep all major changes traceable for fair comparison in experiments/paper writing.

## Upstream Source

- Upstream project: `YOLOv13` (original open-source repository)
- Upstream README snapshot: [README_YOLO13.MD](./README_YOLO13.MD)
- Upstream commit/tag: `TODO: fill before release`

## Current Status

- [x] Original README preserved as `README_YOLO13.MD`
- [x] Baseline adaptation README created
- [ ] OBB head/task integration
- [ ] OBB label/data pipeline adaptation
- [ ] Baseline vs OBB-adapted experiment protocol

## Reproducibility Notes

- All adaptation-related modifications will be documented in commit history and/or `docs/`.
- Baseline behavior should remain reproducible before introducing OBB changes.

## Planned Next Steps

1. Freeze baseline environment and training command.
2. Add minimal OBB task entry (model parser + head + loss + postprocess).
3. Validate one end-to-end OBB training run.
4. Record ablation-ready experiment configs.

## Acknowledgement

This work is based on the original YOLOv13 open-source project.
We sincerely thank the original authors and contributors for their excellent work.

Please cite and acknowledge the original YOLOv13 project first when using this adaptation.
