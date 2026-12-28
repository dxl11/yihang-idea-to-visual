"""Cover/body background plates: original+processed vs default-only."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents" / "skills" / "yihang-idea-to-visual"
PROMPTS = SKILL / "assets" / "templates" / "photo-background-prompts"
SCRIPT = SKILL / "scripts" / "prepare_photo_background.py"


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
    )


def test_prompt_catalog_complete():
    catalog = json.loads((PROMPTS / "catalog.json").read_text(encoding="utf-8"))
    assert catalog["module"] == "photo-background"
    assert catalog["rules"]["user_upload_offers_original_and_processed"] is True
    assert catalog["rules"]["no_upload_processed_only"] is True
    assert catalog["rules"]["no_upload_forbids_original_variant"] is True
    assert (PROMPTS / "base-prompt.md").is_file()
    ids = {s["id"] for s in catalog["styles"]}
    assert ids == {
        "01-soft-editorial",
        "02-film-atmosphere",
        "03-airy-wash",
        "04-default-generated",
    }
    for style in catalog["styles"]:
        assert (PROMPTS / style["prompt_path"]).is_file()


def test_upload_offers_original_and_processed(tmp_path: Path):
    photo = tmp_path / "drinks.jpg"
    Image.new("RGB", (1200, 1600), (180, 140, 90)).save(photo, format="JPEG")
    job_path = tmp_path / "job.json"
    proc = _run(
        [
            "--photo",
            str(photo),
            "--style-id",
            "01-soft-editorial",
            "--output-background",
            str(tmp_path / "bg.png"),
            "--job-out",
            str(job_path),
        ]
    )
    assert proc.returncode == 0, proc.stderr
    job = json.loads(job_path.read_text(encoding="utf-8"))
    assert job["has_user_photo"] is True
    ids = [v["id"] for v in job["variants"]]
    assert ids == ["original", "processed"]
    assert all("cover" in v["applies_to"] and "body" in v["applies_to"] for v in job["variants"])
    assert job["rules"]["user_upload_offers_original_and_processed"] is True
    assert Path(job["variants"][0]["plate"]).is_file()


def test_no_upload_processed_only_no_original(tmp_path: Path):
    job_path = tmp_path / "job.json"
    proc = _run(
        [
            "--output-background",
            str(tmp_path / "default.png"),
            "--job-out",
            str(job_path),
        ]
    )
    assert proc.returncode == 0, proc.stderr
    job = json.loads(job_path.read_text(encoding="utf-8"))
    assert job["has_user_photo"] is False
    ids = [v["id"] for v in job["variants"]]
    assert ids == ["processed"]
    assert job["style_id"] == "04-default-generated"
    assert job["rules"]["no_upload_forbids_original_variant"] is True
    assert job["source_absolute_path"] is None


def test_missing_photo_fails(tmp_path: Path):
    proc = _run(
        [
            "--photo",
            str(tmp_path / "missing.jpg"),
            "--output-background",
            str(tmp_path / "bg.png"),
        ]
    )
    assert proc.returncode != 0


def test_skill_documents_dual_plates():
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    ref = (SKILL / "references" / "photo-background.md").read_text(encoding="utf-8")
    blob = skill + ref
    assert "original" in blob.lower() and "processed" in blob.lower()
    assert "prepare_photo_background.py" in blob
    assert "04-default-generated" in ref or "default" in blob.lower()
