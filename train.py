from __future__ import annotations
from pathlib import Path
from utils import load_yaml, ensure_dir, build_ultralytics_data_yaml, pick_device, map_arch_to_weights, log

def main(cfg_path: str | Path = "train_config.yaml"):
    cfg = load_yaml(cfg_path)

    out_dir = ensure_dir("artifacts")
    data_yaml = out_dir / "data_ultralytics.yaml"
    build_ultralytics_data_yaml(cfg, data_yaml)

    prefer = cfg.get("performance", {}).get("device", "auto")
    device = pick_device(prefer)
    log(f"Device selected: {device}")

    from ultralytics import YOLO

    arch = cfg["model"]["architecture"]
    weights = map_arch_to_weights(arch) if cfg["model"].get("pretrained", True) else None
    model = YOLO(weights) if weights else YOLO(arch)

    t = cfg["training"]
    a = cfg["augmentation"]
    out = cfg["output"]

|    overrides = {
        "data": str(data_yaml),
        "epochs": int(t["epochs"]),
        "batch": int(t["batch_size"]),
        "imgsz": int(t["imgsz"]),
        "workers": int(t.get("workers", 4)),
        "device": device,
        "lr0": float(t["learning_rate"]),
        "momentum": float(t["momentum"]),
        "weight_decay": float(t["weight_decay"]),
        "warmup_epochs": float(t["warmup_epochs"]),
        "warmup_momentum": float(t["warmup_momentum"]),
        "warmup_bias_lr": float(t["warmup_bias_lr"]),
        "box": float(t["box"]),
        "cls": float(t["cls"]),
        "dfl": float(t["dfl"]),
        "hsv_h": float(a["hsv_h"]),
        "hsv_s": float(a["hsv_s"]),
        "hsv_v": float(a["hsv_v"]),
        "degrees": float(a["degrees"]),
        "translate": float(a["translate"]),
        "scale": float(a["scale"]),
        "shear": float(a["shear"]),
        "perspective": float(a["perspective"]),
        "flipud": float(a["flipud"]),
        "fliplr": float(a["fliplr"]),
        "mosaic": float(a["mosaic"]),
        "mixup": float(a["mixup"]),
        "copy_paste": float(a["copy_paste"]),
        "project": out["project"],
        "name": out["name"],
        "save_period": int(out["save_period"]),
        "verbose": True
    }

    log("Starting training...")
    results = model.train(**overrides)
    log(f"Training done. Best weights -> {results.get('best', 'runs/detect/fruit_detection/weights/best.pt')}")

if __name__ == "__main__":
    main()
