from __future__ import annotations
from pathlib import Path
from typing import Optional
from utils import load_yaml, pick_device, log

def run_inference(cfg_path: str | Path = "inference_config.yaml", source_override: Optional[str] = None):
    from ultralytics import YOLO

    cfg = load_yaml(cfg_path)

    prefer = cfg.get("performance", {}).get("device", "auto")
    device = pick_device(prefer)

    m = cfg["model"]
    i = cfg["input"]
    o = cfg["output"]

    weights = m["weights_path"]
    source = source_override if source_override is not None else i.get("source", "samples")

    model = YOLO(weights)

    args = dict(
        source=source,
        conf=m["confidence_threshold"],
        iou=m["iou_threshold"],
        imgsz=i["image_size"],
        device=device,
        save=o["save_results"],
        save_txt=o["save_txt"],
        save_conf=o["save_conf"],
        project=o.get("results_dir","results"),
        name="predictions",
        max_det=m["max_detections"],
        vid_stride=1,
        stream=False
    )

    include = cfg["classes"].get("include", [])
    exclude = cfg["classes"].get("exclude", [])
    if include:
        args["classes"] = include

    log(f"Device: {device} | Weights: {weights} | Source: {source}")
    results = model.predict(**args)

    if exclude:
        for r in results:
            keep = [idx for idx, c in enumerate(r.boxes.cls.tolist()) if int(c) not in exclude]
            r.boxes = r.boxes[keep]  # type: ignore

    log("Inference finished. Check the 'results/predictions' folder.")
    return results

if __name__ == "__main__":
    run_inference()
