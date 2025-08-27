import json, os
from .core import InventorySystem

def save_system(sys: InventorySystem, path: str) -> None:
    d = sys.to_dict()
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(d, f, indent=2)
    print(f"Saved state to {path}")

def load_system(path: str) -> InventorySystem:
    if not os.path.exists(path):
        return InventorySystem()
    with open(path, 'r', encoding='utf-8') as f:
        d = json.load(f)
    return InventorySystem.from_dict(d)
