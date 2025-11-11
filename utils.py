from __future__ import annotations
import yaml
from pathlib import Path
from typing import Dict, Any

def ensure_dir(path: Path | str) -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p

def load_yaml(path: Path | str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

def save_yaml(obj: Dict[str, Any], path: Path | str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(obj, f, allow_unicode=True, sort_keys=False)

def pick_device(prefer: str = "auto") -> str:
    # Choose device with preference for Apple Silicon mps when available.
    # prefer: "auto" | "mps" | "cpu" | "cuda"
    try:
        import torch
    except Exception:
        return "cpu"

    if prefer in ("mps", "auto"):
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return "mps"
    if prefer in ("cuda", "auto"):
        if torch.cuda.is_available():
            return "0"
    return "cpu"

def build_ultralytics_data_yaml(cfg: Dict[str, Any], out_path: Path) -> Path:
    # Convert our structured config into the Ultralytics data.yaml format.
    data = cfg["data"]
    u = {
        "path": ".",
        "train": data["train_images"],
        "val": data["val_images"],
        "test": data.get("test_images", ""),
        "names": data["names"],
        "nc": data["nc"],
    }
    save_yaml(u, out_path)
    return out_path

def count_images(folder: Path | str, exts=(".jpg", ".jpeg", ".png", ".bmp")) -> int:
    p = Path(folder)
    if not p.exists():
        return 0
    return sum(1 for x in p.rglob("*") if x.suffix.lower() in exts)

def dataset_summary(cfg: Dict[str, Any]) -> Dict[str, int]:
    d = cfg["data"]
    return {
        "train_images": count_images(d["train_images"]),
        "val_images": count_images(d["val_images"]),
        "test_images": count_images(d["test_images"]),
    }

def map_arch_to_weights(arch: str) -> str:
    arch = arch.lower().strip()
    if arch not in {"yolov8n", "yolov8s", "yolov8m", "yolov8l", "yolov8x"}:
        arch = "yolov8n"
    return f"{arch}.pt"

def log(msg: str) -> None:
    print(f"[FRUIT] {msg}", flush=True)
