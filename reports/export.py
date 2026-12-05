import csv, json
from pathlib import Path
from datetime import datetime

def export_report(data, directory="reports"):
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = path / f"cace_benchmark_{stamp}.json"
    out.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return out
