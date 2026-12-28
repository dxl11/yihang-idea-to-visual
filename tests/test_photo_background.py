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
    assert catalog["rules"]["prompt_processing_requires_host_image_tool"] is True
    assert catalog["rules"]["no_image_tool_continues_with_local_plates"] is True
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
    original = Image.open(job["variants"][0]["plate"])
    assert original.size == (1080, 1440)
    assert job["image_capability"]["continue_pipeline"] is True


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
    assert "local" in blob.lower()
    assert "continue" in blob.lower() or "继续" in blob


def test_unavailable_tool_writes_local_plates_and_continues(tmp_path: Path):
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
            "--image-tool",
            "unavailable",
        ]
    )
    assert proc.returncode == 0, proc.stderr
    job = json.loads(job_path.read_text(encoding="utf-8"))
    assert job["image_capability"]["prompt_processing"] == "skipped_no_tool"
    assert job["image_capability"]["continue_pipeline"] is True
    processed = job["variants"][1]
    assert processed["method"] == "local_fallback"
    assert processed["prompt_processed"] is False
    assert Path(processed["plate"]).is_file()
    assert Image.open(processed["plate"]).size == (1080, 1440)
    assert Path(job["local_plates"]["original_plate"]).is_file()
    assert Path(job["local_plates"]["local_fallback_plate"]).is_file()
    assert not (tmp_path / "bg.png").exists()


def test_failed_generation_uses_same_continue_path(tmp_path: Path):
    photo = tmp_path / "shot.jpg"
    Image.new("RGB", (800, 800), (90, 90, 120)).save(photo, format="JPEG")
    job_path = tmp_path / "job.json"
    proc = _run(
        [
            "--photo",
            str(photo),
            "--output-background",
            str(tmp_path / "processed.png"),
            "--job-out",
            str(job_path),
            "--image-tool",
            "failed",
        ]
    )
    assert proc.returncode == 0, proc.stderr
    job = json.loads(job_path.read_text(encoding="utf-8"))
    assert job["image_capability"]["prompt_processing"] == "skipped_tool_failed"
    assert job["variants"][1]["method"] == "local_fallback"


def test_no_upload_unavailable_writes_default_plate(tmp_path: Path):
    job_path = tmp_path / "job.json"
    proc = _run(
        [
            "--output-background",
            str(tmp_path / "default.png"),
            "--job-out",
            str(job_path),
            "--image-tool",
            "unavailable",
        ]
    )
    assert proc.returncode == 0, proc.stderr
    job = json.loads(job_path.read_text(encoding="utf-8"))
    assert job["has_user_photo"] is False
    assert [v["id"] for v in job["variants"]] == ["processed"]
    plate = Path(job["variants"][0]["plate"])
    assert plate.is_file()
    assert Image.open(plate).size == (1080, 1440)
    assert job["variants"][0]["method"] == "local_fallback"


def test_original_fit_does_not_stretch(tmp_path: Path):
    photo = tmp_path / "wide.jpg"
    img = Image.new("RGB", (400, 200), (20, 20, 20))
    for x in range(175, 225):
        for y in range(75, 125):
            img.putpixel((x, y), (220, 40, 40))
    img.save(photo, format="PNG")
    job_path = tmp_path / "job.json"
    proc = _run(
        [
            "--photo",
            str(photo),
            "--output-background",
            str(tmp_path / "bg.png"),
            "--job-out",
            str(job_path),
            "--width",
            "100",
            "--height",
            "150",
            "--image-tool",
            "unavailable",
        ]
    )
    assert proc.returncode == 0, proc.stderr
    job = json.loads(job_path.read_text(encoding="utf-8"))
    plate = Image.open(job["local_plates"]["original_plate"]).convert("RGB")
    assert plate.size == (100, 150)
    # cover-center of 400x200 onto 100x150 scales by 0.75; 50px square stays square.
    reds = [
        (x, y)
        for y in range(150)
        for x in range(100)
        if plate.getpixel((x, y))[0] > 160 and plate.getpixel((x, y))[1] < 90
    ]
    assert reds
    xs = [p[0] for p in reds]
    ys = [p[1] for p in reds]
    width = max(xs) - min(xs) + 1
    height = max(ys) - min(ys) + 1
    assert abs(width - height) <= 4
