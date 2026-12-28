#!/usr/bin/env python3
"""Prepare cover/body background-plate jobs and local fallback plates.

With a user photo: emit original + processed variants.
With no photo: emit default processed only (no original variant).

Always writes local PNG plates with Pillow so typesetting can continue
when the host has no image tool. Prompt-processed pixels are never faked.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    from PIL import Image, ImageDraw, ImageEnhance
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Pillow is required. Install with: pip install Pillow") from exc


class PrepareError(Exception):
    """Raised when the user photo cannot be prepared."""


PROMPT_DIR_NAME = "photo-background-prompts"
DEFAULT_STYLE = "01-soft-editorial"
DEFAULT_NO_UPLOAD_STYLE = "04-default-generated"
IMAGE_TOOL_CHOICES = ("unknown", "available", "unavailable", "failed")
CREAM = (243, 237, 227)
CREAM_DEEP = (228, 218, 204)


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


def load_rgb(path: Path) -> Image.Image:
    """Load an image as RGB.

    Args:
        path: Image path.

    Returns:
        RGB image.

    Raises:
        PrepareError: If the file cannot be opened.
    """
    try:
        with Image.open(path) as img:
            return img.convert("RGB")
    except OSError as exc:
        raise PrepareError(f"cannot open {path}: {exc}") from exc


def fit_cover_center(image: Image.Image, canvas: Tuple[int, int]) -> Image.Image:
    """Fit an image into the canvas with cover-center crop and no stretch.

    Args:
        image: Source RGB image.
        canvas: Target (width, height).

    Returns:
        Canvas-sized RGB image.

    Raises:
        PrepareError: On invalid canvas size.
    """
    width, height = canvas
    if width <= 0 or height <= 0:
        raise PrepareError("invalid canvas size")
    src_w, src_h = image.size
    if src_w < 1 or src_h < 1:
        raise PrepareError("invalid source size")
    scale = max(width / src_w, height / src_h)
    new_w = max(1, int(round(src_w * scale)))
    new_h = max(1, int(round(src_h * scale)))
    resized = image.resize((new_w, new_h), Image.Resampling.LANCZOS)
    left = max(0, (new_w - width) // 2)
    top = max(0, (new_h - height) // 2)
    return resized.crop((left, top, left + width, top + height))


def save_png(image: Image.Image, path: Path) -> Path:
    """Write a PNG plate.

    Args:
        image: RGB image.
        path: Destination path.

    Returns:
        Written path.

    Raises:
        PrepareError: On I/O failure.
    """
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path, format="PNG", optimize=True)
    except OSError as exc:
        raise PrepareError(f"failed to save {path}: {exc}") from exc
    return path


def make_original_plate(photo: Path, canvas: Tuple[int, int]) -> Image.Image:
    """Build the original-photo plate fitted to the canvas.

    Args:
        photo: User source photo.
        canvas: Target size.

    Returns:
        Fitted RGB plate.

    Raises:
        PrepareError: On decode or size errors.
    """
    return fit_cover_center(load_rgb(photo), canvas)


def make_local_fallback_plate(photo: Path, canvas: Tuple[int, int]) -> Image.Image:
    """Build a local fallback plate when prompt processing is unavailable.

    This is a Pillow wash of the source photo. It is not prompt processing.

    Args:
        photo: User source photo.
        canvas: Target size.

    Returns:
        Canvas-sized fallback plate.

    Raises:
        PrepareError: On decode or size errors.
    """
    fitted = make_original_plate(photo, canvas)
    muted = ImageEnhance.Color(fitted).enhance(0.78)
    muted = ImageEnhance.Contrast(muted).enhance(0.92)
    wash = Image.new("RGB", canvas, CREAM)
    blended = Image.blend(muted, wash, 0.28)
    overlay = Image.new("RGBA", canvas, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    width, height = canvas
    band_top = int(height * 0.52)
    for y in range(band_top, height):
        t = (y - band_top) / max(1, height - band_top)
        alpha = int(40 + 90 * t)
        draw.line([(0, y), (width, y)], fill=(*CREAM, alpha))
    return Image.alpha_composite(blended.convert("RGBA"), overlay).convert("RGB")


def make_default_plate(canvas: Tuple[int, int]) -> Image.Image:
    """Build a programmatic default plate when no photo was uploaded.

    Args:
        canvas: Target size.

    Returns:
        Canvas-sized default plate.

    Raises:
        PrepareError: On invalid canvas size.
    """
    width, height = canvas
    if width <= 0 or height <= 0:
        raise PrepareError("invalid canvas size")
    image = Image.new("RGB", canvas, CREAM)
    draw = ImageDraw.Draw(image)
    for y in range(height):
        t = y / max(1, height - 1)
        color = tuple(
            int(CREAM[i] + (CREAM_DEEP[i] - CREAM[i]) * t) for i in range(3)
        )
        draw.line([(0, y), (width, y)], fill=color)
    return image


def tool_blocks_prompt_processing(image_tool: str) -> bool:
    """Return whether prompt processing must be skipped.

    Args:
        image_tool: Host capability flag.

    Returns:
        True when the host cannot or did not produce an image.
    """
    return image_tool in {"unavailable", "failed"}


def materialize_local_plates(
    photo: Optional[Path],
    *,
    plates_dir: Path,
    canvas: Tuple[int, int],
) -> Dict[str, str]:
    """Write local plates that do not require a host image tool.

    Args:
        photo: User photo, or None when no upload.
        plates_dir: Destination directory.
        canvas: Target size.

    Returns:
        Absolute plate paths keyed by role.

    Raises:
        PrepareError: On decode, size, or I/O failures.
    """
    plates: Dict[str, str] = {}
    if photo is not None:
        original_path = plates_dir / "original_plate.png"
        fallback_path = plates_dir / "local_fallback_plate.png"
        save_png(make_original_plate(photo, canvas), original_path)
        save_png(make_local_fallback_plate(photo, canvas), fallback_path)
        plates["original_plate"] = str(original_path.resolve())
        plates["local_fallback_plate"] = str(fallback_path.resolve())
    else:
        default_path = plates_dir / "default_plate.png"
        save_png(make_default_plate(canvas), default_path)
        plates["default_plate"] = str(default_path.resolve())
        plates["local_fallback_plate"] = str(default_path.resolve())
    return plates


def build_job(
    photo: Optional[Path],
    *,
    style_id: Optional[str],
    prompt_dir: Path,
    output_background: Path,
    canvas: tuple[int, int] = (1080, 1440),
    image_tool: str = "unknown",
    plates_dir: Optional[Path] = None,
    materialize: bool = True,
) -> Dict[str, Any]:
    """Build a background-plate job for cover and body pages.

    Args:
        photo: User source photo, or None when no upload.
        style_id: Recipe id. Defaults depend on whether a photo exists.
        prompt_dir: Built-in prompt directory.
        output_background: Intended processed PNG path.
        canvas: Target canvas size.
        image_tool: Host image capability: unknown/available/unavailable/failed.
        plates_dir: Directory for local PNG plates. Defaults to the parent of
            ``output_background``.
        materialize: Write local plates when True.

    Returns:
        Job dictionary with ``variants``.

    Raises:
        PrepareError: On catalog/style/photo/capability failures.
    """
    if image_tool not in IMAGE_TOOL_CHOICES:
        raise PrepareError(
            f"unknown image_tool {image_tool!r}; known: {', '.join(IMAGE_TOOL_CHOICES)}"
        )
    catalog = load_catalog(prompt_dir)
    has_photo = photo is not None
    skip_prompt = tool_blocks_prompt_processing(image_tool)
    local_dir = plates_dir or output_background.parent
    local_plates: Dict[str, str] = {}
    if materialize:
        local_plates = materialize_local_plates(
            photo, plates_dir=local_dir, canvas=canvas
        )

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
        original_plate = local_plates.get("original_plate") or str(photo.resolve())
        fallback_plate = local_plates.get("local_fallback_plate") or original_plate
        processed_plate = fallback_plate if skip_prompt else str(output_background)
        processed_role = (
            "local fallback plate; prompt processing skipped"
            if skip_prompt
            else "prompt-processed background plate"
        )
        variants = [
            {
                "id": "original",
                "enabled": True,
                "role": "user original as background plate",
                "plate": original_plate,
                "method": "local_fit",
                "applies_to": ["cover", "body"],
            },
            {
                "id": "processed",
                "enabled": True,
                "role": processed_role,
                "plate": processed_plate,
                "method": "local_fallback" if skip_prompt else "host_prompt_process",
                "prompt_processed": False if skip_prompt else None,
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
            "If the host has an image tool, process the photo with the chosen recipe "
            "and native reference_image_paths.",
            "If the host has no image tool or generation fails, disclose that, keep "
            "local original/fallback plates, and continue typesetting.",
            "Never label a local fallback plate as prompt-processed.",
            "Fit original to 3:4 without stretching the subject; do not overwrite source.",
            "Typeset Chinese with render_pages.py on the chosen plate.",
        ]
        source_path = str(photo.resolve())
        native_ref = True
        typesetting_plate = fallback_plate if skip_prompt else original_plate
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
        default_plate = local_plates.get("default_plate") or str(output_background)
        if skip_prompt:
            processed_plate = default_plate
            processed_role = "local default plate; prompt generation skipped"
            processed_method = "local_fallback"
        else:
            processed_plate = str(output_background)
            processed_role = "default generated background (no original variant)"
            processed_method = "host_prompt_process"
        variants = [
            {
                "id": "processed",
                "enabled": True,
                "role": processed_role,
                "plate": processed_plate,
                "method": processed_method,
                "prompt_processed": False if skip_prompt else None,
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
            "If the host has an image tool, generate the default processed plate.",
            "If the host has no image tool or generation fails, use the local "
            "default plate and continue typesetting.",
            "Never invent an original-photo background.",
            "Typeset Chinese with render_pages.py on the generated or fallback plate.",
        ]
        source_path = None
        native_ref = False
        typesetting_plate = processed_plate

    if skip_prompt:
        prompt_status = "skipped_no_tool" if image_tool == "unavailable" else "skipped_tool_failed"
        continue_pipeline = True
        disclose = (
            "Host image generation is unavailable or failed. Local plates were "
            "prepared. Prompt processing was not performed."
        )
    elif image_tool == "available":
        prompt_status = "attempt"
        continue_pipeline = True
        disclose = (
            "Host image tool is available. Attempt prompt processing; if it fails, "
            "rerun with --image-tool failed and continue with local plates."
        )
    else:
        prompt_status = "attempt_if_tool_available"
        continue_pipeline = True
        disclose = (
            "Attempt prompt processing only when the host exposes a real image "
            "tool. Otherwise use local plates and continue."
        )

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
        "local_plates": local_plates,
        "image_capability": {
            "host_image_tool": image_tool,
            "prompt_processing": prompt_status,
            "continue_pipeline": continue_pipeline,
            "typesetting_plate": typesetting_plate,
            "disclose": disclose,
            "never_fake_prompt_processing": True,
        },
        "rules": {
            "cover_and_body_use_same_plate_policy": True,
            "user_upload_offers_original_and_processed": has_photo,
            "no_upload_processed_only": not has_photo,
            "no_upload_forbids_original_variant": not has_photo,
            "native_image_reference_required_for_processed_from_user_photo": native_ref,
            "prompt_processing_requires_host_image_tool": True,
            "no_image_tool_continues_with_local_plates": True,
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
        description="Prepare user photo to editorial background job and local plates"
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
    parser.add_argument(
        "--plates-dir",
        type=Path,
        default=None,
        help="Directory for local PNG plates (default: parent of --output-background)",
    )
    parser.add_argument(
        "--image-tool",
        choices=list(IMAGE_TOOL_CHOICES),
        default="unknown",
        help="Host image capability: unknown, available, unavailable, or failed",
    )
    parser.add_argument(
        "--no-materialize",
        action="store_true",
        help="Skip writing local PNG plates (job JSON only)",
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
            image_tool=args.image_tool,
            plates_dir=args.plates_dir,
            materialize=not args.no_materialize,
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
