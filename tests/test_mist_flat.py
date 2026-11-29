import json
import os
import zipfile
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BUILD_DIR = os.path.join(ROOT, "build", "pngs")
DIST_DIR = os.path.join(ROOT, "dist")


def test_generated_pngs_complete_and_valid():
    with open(os.path.join(BUILD_DIR, "build_map.json"), "r", encoding="utf-8") as f:
        m = json.load(f)
    assert len(m["xmb10p"]) == 36
    assert len(m["xmb11"]) == 36
    for dev in ("xmb10p", "xmb11"):
        for entry in m[dev]:
            im = Image.open(os.path.join(BUILD_DIR, entry["png"]))
            assert im.size == (112, 112), f"{entry['png']} wrong size {im.size}"
            assert im.mode == "RGBA"
    can = Image.open(os.path.join(BUILD_DIR, m["canopus_png"]))
    assert can.size == (117, 117)


def test_crpacks_contain_all_36_slots_plus_canopus():
    for dev in ("xmb10p", "xmb11"):
        pack = os.path.join(DIST_DIR, f"mist_flat-{dev}.crpack")
        assert os.path.exists(pack), f"missing {pack}"
        with zipfile.ZipFile(pack, "r") as z:
            names = set(z.namelist())
            assert "corona.json" in names
            assert "canopus/manager_icon.bin" in names
            bins = [n for n in names if n.startswith("app/") and n.endswith(".bin")]
            assert len(bins) == 36, f"{dev} expected 36 app bins, got {len(bins)}"
            meta = json.loads(z.read("corona.json").decode("utf-8"))
            assert meta["themeId"] == "mistflat"
            assert meta["format"] == "canopus-resource-pack"
            assert meta["targets"] == [dev]
