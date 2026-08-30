"""Portfolio artefacts.

Reproducibility is the point of this project, so the invariant is checked
rather than assumed: every chart in public/img is produced by a notebook cell,
and every chart a slide references exists on disk. Both broke during the build.
"""
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
IMG, NOTEBOOKS, JSON_DIR = ROOT / "public" / "img", ROOT / "notebooks", ROOT / "public" / "json"


def _charts_on_disk():
    return {p.stem for p in IMG.glob("*.png")}


def _charts_produced_by_notebooks():
    produced = set()
    for nb_path in NOTEBOOKS.glob("*.ipynb"):
        nb = json.loads(nb_path.read_text())
        for cell in nb["cells"]:
            if cell["cell_type"] == "code":
                produced |= set(re.findall(r"save_fig\(\s*['\"]([\w-]+)['\"]",
                                           "".join(cell["source"])))
    return produced


@pytest.mark.skipif(not IMG.exists(), reason="portfolio layer not built")
def test_every_chart_has_a_producing_cell():
    orphans = _charts_on_disk() - _charts_produced_by_notebooks()
    assert orphans == set(), f"in public/img but produced by no cell: {sorted(orphans)}"


@pytest.mark.skipif(not IMG.exists(), reason="portfolio layer not built")
def test_no_cell_writes_a_chart_that_is_missing():
    missing = _charts_produced_by_notebooks() - _charts_on_disk()
    assert missing == set(), f"written by a cell but absent from public/img: {sorted(missing)}"


@pytest.mark.skipif(not JSON_DIR.exists(), reason="views not generated")
def test_slides_reference_only_existing_charts():
    missing = []
    for f in JSON_DIR.glob("storyline-*.json"):
        for chapter in json.loads(f.read_text()).get("chapters", []):
            for slide in chapter.get("slides", []):
                for item in slide.get("content", []):
                    if item.get("type") != "chart_refs":
                        continue
                    for ref in item.get("items", []):
                        stem = ref["source"].removesuffix(".png")
                        if not (IMG / f"{stem}.png").exists():
                            missing.append((f.name, ref["source"]))
    assert missing == [], f"dead chart references: {missing}"


@pytest.mark.skipif(not JSON_DIR.exists(), reason="views not generated")
def test_title_and_closing_sublines_agree_across_views():
    """Clicking hub -> title -> closing puts these side by side; a mismatch
    is immediately visible."""
    titles, closings = set(), set()
    for f in JSON_DIR.glob("storyline-*.json"):
        for chapter in json.loads(f.read_text()).get("chapters", []):
            for slide in chapter.get("slides", []):
                if slide.get("role") == "title":
                    titles.add((slide["title"], tuple(slide["subtitle"])))
                elif slide.get("role") == "closing":
                    closings.add((slide["title"], slide["subtitle"]))
    assert len(titles) == 1, f"title slides disagree: {titles}"
    assert len(closings) == 1, f"closing slides disagree: {closings}"
    (t_title, t_sub), (c_title, c_sub) = titles.pop(), closings.pop()
    assert t_title == c_title
    assert "<br>".join(t_sub) == c_sub, "title list and closing string differ"
