"""Build the static dashboard for Render using only the standard library."""
import json
from shutil import copyfile

from app import ASSETS, ROOT, dashboard_data


def build_site(output):
    data = dashboard_data()
    if not data.get("monthly_trend"):
        raise ValueError("Missing monthly data in results/")
    output.mkdir(exist_ok=True)
    for name, _ in ASSETS.values():
        copyfile(ROOT / "web" / name, output / name)
    (output / "data.json").write_text(json.dumps(data), encoding="utf-8")


if __name__ == "__main__":
    build_site(ROOT / "dist")
