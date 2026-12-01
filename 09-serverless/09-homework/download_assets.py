import hashlib
import json
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "asset_manifest.json"
ASSETS = {
    "model": "hair_classifier_v1.onnx",
    "external_data": "hair_classifier_v1.onnx.data",
    "sample_image": "sample.jpeg",
}


def check_assets():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for key, filename in ASSETS.items():
        path = ROOT / filename
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != manifest[key]["sha256"]:
            raise ValueError(f"SHA-256 mismatch for {filename}")
        print(f"{filename}: SHA-256 OK")


def download_assets():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for key, filename in ASSETS.items():
        path = ROOT / filename
        asset = manifest[key]
        if path.exists():
            if hashlib.sha256(path.read_bytes()).hexdigest() != asset["sha256"]:
                raise ValueError(f"SHA-256 mismatch for existing {filename}")
            continue

        with urlopen(asset["url"], timeout=60) as response:
            content = response.read()
        if hashlib.sha256(content).hexdigest() != asset["sha256"]:
            raise ValueError(f"SHA-256 mismatch for downloaded {filename}")
        path.write_bytes(content)

    check_assets()


if __name__ == "__main__":
    download_assets()
