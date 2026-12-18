import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def load_store(filename):
    path = ROOT / filename
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as store_file:
        return json.load(store_file)


def save_store(filename, data):
    path = ROOT / filename
    temporary_path = path.with_suffix(".tmp")
    with temporary_path.open("w", encoding="utf-8") as store_file:
        json.dump(data, store_file, indent=2)
        store_file.write("\n")
    temporary_path.replace(path)
