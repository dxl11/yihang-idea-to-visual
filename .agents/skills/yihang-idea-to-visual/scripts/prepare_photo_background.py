#!/usr/bin/env python3
"""Prepare cover/body background-plate jobs.

With a user photo: emit original + processed variants.
With no photo: emit default processed only (no original variant).

Does not generate pixels. Host image tools consume the job manifest.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from PIL import Image
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Pillow is required. Install with: pip install Pillow") from exc


class PrepareError(Exception):
    """Raised when the user photo cannot be prepared."""


PROMPT_DIR_NAME = "photo-background-prompts"
DEFAULT_STYLE = "01-soft-editorial"
DEFAULT_NO_UPLOAD_STYLE = "04-default-generated"


def _utc_now() -> str:
    """Return UTC ISO-8601 timestamp.

    Returns:
        Timestamp with Z suffix.
    """
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def skill_prompt_dir(script_file: Path) -> Path:
    """Resolve built-in photo-background prompt directory.

    Args:
        script_file: This script's path.

    Returns:
        Directory containing catalog.json and recipes.
    """
    skill_root = script_file.resolve().parents[1]
    return skill_root / "assets" / "templates" / PROMPT_DIR_NAME


def load_catalog(prompt_dir: Path) -> Dict[str, Any]:
    """Load photo-background prompt catalog.

    Args:
        prompt_dir: Prompt directory.

    Returns:
        Catalog dictionary.

    Raises:
        PrepareError: If catalog is missing or invalid.
    """
    path = prompt_dir / "catalog.json"
    if not path.is_file():
        raise PrepareError(f"catalog not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PrepareError(f"invalid catalog: {exc}") from exc
    if not isinstance(data.get("styles"), list) or not data["styles"]:
        raise PrepareError("catalog.styles must be a non-empty list")
    return data


def verify_photo(path: Path) -> Dict[str, Any]:
    """Open a user photo and return technical facts.

    Args:
        path: Source image path.

    Returns:
        Width/height/format report.

    Raises:
        PrepareError: If the file is missing or cannot be decoded.
    """
    if not path.is_file():
        raise PrepareError(f"photo not found: {path}")
    try:
        with Image.open(path) as img:
            img.load()
            width, height = img.size
            fmt = img.format or path.suffix.lstrip(".").upper()
    except OSError as exc:
        raise PrepareError(f"cannot open photo {path}: {exc}") from exc
    if width < 32 or height < 32:
        raise PrepareError(f"photo too small: {width}x{height}")
    return {"width": width, "height": height, "format": fmt}


def resolve_style(catalog: Dict[str, Any], style_id: str, prompt_dir: Path) -> Dict[str, Any]:
    """Resolve a catalog style and its prompt files.

    Args:
        catalog: Loaded catalog.
        style_id: Recipe id.
        prompt_dir: Prompt directory.

    Returns:
        Dict with style metadata and prompt paths.

    Raises:
        PrepareError: Unknown id or missing files.
    """
    styles = {str(s.get("id")): s for s in catalog["styles"]}
    if style_id not in styles:
        known = ", ".join(sorted(styles))
        raise PrepareError(f"unknown style_id {style_id!r}; known: {known}")
    style = styles[style_id]
    base_path = prompt_dir / str(catalog.get("base_prompt") or "base-prompt.md")
    recipe_path = prompt_dir / str(style.get("prompt_path") or f"{style_id}.md")
    if not base_path.is_file():
        raise PrepareError(f"base prompt missing: {base_path}")
    if not recipe_path.is_file():
        raise PrepareError(f"recipe missing: {recipe_path}")
    return {"style": style, "base_path": base_path, "recipe_path": recipe_path}


def build_job(
    photo: Optional[Path],
    *,
    style_id: Optional[str],
    prompt_dir: Path,
    output_background: Path,
    canvas: tuple[int, int] = (1080, 1440),
) -> Dict[str, Any]:
    """Build a background-plate job for cover and body pages.

    Args:
        photo: User source photo, or None when no upload.
        style_id: Recipe id. Defaults depend on whether a photo exists.
        prompt_dir: Built-in prompt directory.
        output_background: Intended processed PNG path.
        canvas: Target canvas size.

    Returns:
        Job dictionary with ``variants``.

    Raises:
        PrepareError: On catalog/style/photo failures.
    """
    catalog = load_catalog(prompt_dir)
    has_photo = photo is not None
    if has_photo:
        assert photo is not None
        facts = verify_photo(photo)
        chosen = style_id or DEFAULT_STYLE
        resolved = resolve_style(catalog, chosen, prompt_dir)
        if resolved["style"].get("requires_user_photo") is False:
            raise PrepareError(
                f"{chosen} is a no-upload default style; pass a user-photo style "
                "when --photo is set"
            )
        variants = [
            {
                "id": "original",
                "enabled": True,
                "role": "user original as background plate",
                "plate": str(photo.resolve()),
                "applies_to": ["cover", "body"],
            },
            {
                "id": "processed",
                "enabled": True,
                "role": "prompt-processed background plate",
                "plate": str(output_background),
                "applies_to": ["cover", "body"],
            },
        ]
        host_hint = {
            "cursor_generate_image": {
                "param": "reference_image_paths",
                "values": [str(photo.resolve())],
                "aspect_ratio": "3:4",
            }
        }
        checklist = [
            "Cover AND body pages use this uploaded photo as the background plate.",
            "Offer BOTH variants: original plate and processed plate.",
            "Pass the user photo into GenerateImage.reference_image_paths for processed.",
            "Fit original to 3:4 without stretching the subject; do not overwrite source.",
            "Typeset Chinese with render_pages.py on the chosen plate.",
        ]
        source_path = str(photo.resolve())
        native_ref = True
    else:
        chosen = style_id or str(
            catalog.get("default_no_upload_style") or DEFAULT_NO_UPLOAD_STYLE
        )
        resolved = resolve_style(catalog, chosen, prompt_dir)
        if resolved["style"].get("requires_user_photo") is True:
            raise PrepareError(
                f"{chosen} requires a user photo; omit --photo and use "
                f"{DEFAULT_NO_UPLOAD_STYLE} for default plates"
            )
        facts = None
        variants = [
            {
                "id": "processed",
                "enabled": True,
                "role": "default generated background (no original variant)",
                "plate": str(output_background),
                "applies_to": ["cover", "body"],
            }
        ]
        host_hint = {
            "cursor_generate_image": {
                "param": "reference_image_paths",
                "values": [],
                "aspect_ratio": "3:4",
                "note": "No user photo; generate from 04-default-generated only.",
            }
        }
        checklist = [
            "No user photo: do NOT offer an original-photo background variant.",
            "Generate default processed plates for cover and body.",
            "Typeset Chinese with render_pages.py on the generated plate.",
        ]
        source_path = None
        native_ref = False

    return {
        "module": "photo-background",
        "skill_id": "yihang-idea-to-visual",
        "created_at": _utc_now(),
        "has_user_photo": has_photo,
        "source_absolute_path": source_path,
        "source": facts,
        "style_id": chosen,
        "style_name_zh": resolved["style"].get("name_zh"),
        "prompt_files": {
            "base": str(resolved["base_path"]),
            "recipe": str(resolved["recipe_path"]),
        },
        "canvas": {"width": canvas[0], "height": canvas[1], "aspect": "3:4"},
        "output_background_path": str(output_background),
        "variants": variants,
        "rules": {
            "cover_and_body_use_same_plate_policy": True,
            "user_upload_offers_original_and_processed": has_photo,
            "no_upload_processed_only": not has_photo,
            "no_upload_forbids_original_variant": not has_photo,
            "native_image_reference_required_for_processed_from_user_photo": native_ref,
            "text_via_render_pages_only": True,
            "image_reference_used": False,
        },
        "host_tool_hint": host_hint,
        "agent_checklist": checklist,
    }


def build_parser() -> argparse.ArgumentParser:
    """Build CLI parser.

    Returns:
        ArgumentParser.
    """
    parser = argparse.ArgumentParser(
        description="Prepare user photo to editorial background job (no pixel gen)"
    )
    parser.add_argument(
        "--photo",
        type=Path,
        default=None,
        help="User source photo. Omit for default processed-only plates.",
    )
    parser.add_argument(
        "--style-id",
        default=None,
        help=f"Recipe id (default: {DEFAULT_STYLE} with photo, {DEFAULT_NO_UPLOAD_STYLE} without)",
    )
    parser.add_argument("--output-background", type=Path, required=True)
    parser.add_argument("--job-out", type=Path, default=None)
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1440)
    parser.add_argument(
        "--prompt-dir",
        type=Path,
        default=None,
        help="Override prompt directory (tests)",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entry.

    Args:
        argv: Optional argv.

    Returns:
        Exit code.
    """
    args = build_parser().parse_args(argv)
    prompt_dir = args.prompt_dir or skill_prompt_dir(Path(__file__))
    try:
        job = build_job(
            args.photo,
            style_id=args.style_id,
            prompt_dir=prompt_dir,
            output_background=args.output_background,
            canvas=(args.width, args.height),
        )
    except PrepareError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    text = json.dumps(job, ensure_ascii=False, indent=2) + "\n"
    if args.job_out:
        try:
            args.job_out.parent.mkdir(parents=True, exist_ok=True)
            args.job_out.write_text(text, encoding="utf-8")
        except OSError as exc:
            print(f"ERROR: cannot write job: {exc}", file=sys.stderr)
            return 1
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
