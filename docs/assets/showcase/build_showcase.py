#!/usr/bin/env python3
"""Build README DEMO showcase images with the project's real render engines.

All outputs are labeled DEMO. Photo-to-Poster uses a local Pillow art panel
because this repository does not bundle a cloud image API.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Pillow is required. Install with: pip install Pillow") from exc


ROOT = Path(__file__).resolve().parents[3]
SKILL = ROOT / ".agents" / "skills" / "yihang-idea-to-visual"
SHOWCASE = Path(__file__).resolve().parent
SRC = SHOWCASE / "src"
RENDER = SKILL / "scripts" / "render_pages.py"
COMPOSE = SKILL / "scripts" / "photo_to_poster" / "compose_poster.py"
VALIDATE = SKILL / "scripts" / "photo_to_poster" / "validate_poster.py"

PAPER = "#F3EEE6"
INK = "#141210"
VERMILION = "#D6451D"
FILM = "#8A847A"


class ShowcaseError(Exception):
    """Raised when a showcase asset cannot be built."""


def find_cjk_font() -> Optional[str]:
    """Return an installed CJK font path when available.

    Returns:
        Font path, or None if no candidate exists.
    """
    candidates = [
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path("/System/Library/Fonts/PingFang.ttc"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
    ]
    for path in candidates:
        if path.exists():
            return str(path)
    return None


def write_json(path: Path, data: Dict[str, Any]) -> None:
    """Write a design JSON document.

    Args:
        path: Destination path.
        data: Design dictionary.

    Raises:
        ShowcaseError: On I/O failure.
    """
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except OSError as exc:
        raise ShowcaseError(f"cannot write {path}: {exc}") from exc


def run_cmd(args: Sequence[str]) -> None:
    """Run a project script and fail on non-zero exit.

    Args:
        args: Command argv.

    Raises:
        ShowcaseError: If the command fails or times out.
    """
    try:
        proc = subprocess.run(
            list(args),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ShowcaseError(f"command failed: {exc}") from exc
    if proc.returncode != 0:
        raise ShowcaseError(proc.stderr or proc.stdout or "command failed")


def base_design(template_id: str) -> Dict[str, Any]:
    """Return a shared 1080x1440 design skeleton.

    Args:
        template_id: Built-in template id.

    Returns:
        Design dictionary.
    """
    return {
        "template_id": template_id,
        "canvas": {"width": 1080, "height": 1440},
        "colors": {
            "background": PAPER,
            "text": INK,
            "primary": VERMILION,
            "secondary": "#DDD4C6",
        },
        "typography": {
            "cjk_font_path": find_cjk_font(),
            "title_size": 64,
            "body_size": 30,
            "caption_size": 22,
            "line_spacing": 1.38,
        },
        "layout": {"margin": 88},
        "shapes": [],
        "images": [],
        "text_blocks": [],
        "folio": {"text": "DEMO", "x": 88, "y": 1348},
    }


def make_demo_photo(path: Path) -> None:
    """Create a labeled synthetic DEMO source photo.

    Args:
        path: Output JPEG path.

    Raises:
        ShowcaseError: On I/O failure.
    """
    image = Image.new("RGB", (1200, 1200), (232, 224, 212))
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 760, 1200, 1200], fill=(214, 204, 190))
    draw.ellipse([180, 280, 520, 860], fill=(46, 42, 38))
    draw.ellipse([230, 250, 470, 360], fill=(214, 69, 29))
    draw.rectangle([640, 340, 980, 900], fill=(243, 238, 230), outline=(20, 18, 16), width=6)
    draw.rectangle([700, 420, 920, 620], fill=(138, 132, 122))
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path, format="JPEG", quality=92)
    except OSError as exc:
        raise ShowcaseError(f"cannot write {path}: {exc}") from exc


def make_demo_art(path: Path) -> None:
    """Create a local Swiss-style DEMO art panel for compose_poster.

    Args:
        path: Output PNG path.

    Raises:
        ShowcaseError: On I/O failure.
    """
    image = Image.new("RGB", (1080, 1440), (243, 238, 230))
    draw = ImageDraw.Draw(image)
    draw.rectangle([0, 0, 1080, 1440], fill=(22, 18, 16))
    draw.rectangle([72, 72, 1008, 1368], outline=(243, 238, 230), width=2)
    draw.rectangle([72, 72, 420, 720], fill=(214, 69, 29))
    draw.ellipse([520, 180, 980, 640], outline=(243, 238, 230), width=3)
    draw.rectangle([520, 760, 980, 980], fill=(243, 238, 230))
    draw.rectangle([72, 1040, 1008, 1368], fill=(42, 36, 30))
    font_path = find_cjk_font()
    try:
        font = ImageFont.truetype(font_path, 36) if font_path else ImageFont.load_default()
        small = ImageFont.truetype(font_path, 22) if font_path else ImageFont.load_default()
    except OSError:
        font = ImageFont.load_default()
        small = font
    draw.text((96, 1088), "DEMO ART PANEL", fill=(243, 238, 230), font=font)
    draw.text((96, 1152), "Local Pillow panel, not a host image API.", fill=(200, 192, 180), font=small)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        image.save(path, format="PNG")
    except OSError as exc:
        raise ShowcaseError(f"cannot write {path}: {exc}") from exc


def build_pages() -> List[Path]:
    """Write design JSON files and render DEMO carousel pages.

    Returns:
        Rendered PNG paths.

    Raises:
        ShowcaseError: On render failure.
    """
    pages: List[tuple[str, Dict[str, Any]]] = []

    cover = base_design("editorial-minimal")
    cover["shapes"] = [
        {"type": "rect", "box": [0, 0, 18, 1440], "fill": VERMILION},
        {"type": "rect", "box": [88, 168, 280, 172], "fill": INK},
    ]
    cover["text_blocks"] = [
        {
            "text": "DEMO  ·  COVER DESIGN",
            "x": 88,
            "y": 196,
            "size": 22,
            "max_width": 880,
            "bottom_limit": 240,
            "color": FILM,
        },
        {
            "text": "把想法做成\n可发布的图文",
            "x": 88,
            "y": 420,
            "size": 78,
            "max_width": 900,
            "bottom_limit": 820,
            "line_spacing": 1.18,
            "color": INK,
        },
        {
            "text": "示例文章，不是真实用户稿件。",
            "x": 88,
            "y": 1180,
            "size": 26,
            "max_width": 860,
            "bottom_limit": 1240,
            "color": FILM,
        },
    ]
    cover["folio"] = {"text": "00  /  DEMO", "x": 88, "y": 1348}
    pages.append(("01-cover.png", cover))

    cover_b = base_design("artistic-journal")
    cover_b["shapes"] = [
        {"type": "rect", "box": [88, 980, 992, 1288], "fill": "#161210"},
    ]
    cover_b["text_blocks"] = [
        {
            "text": "DEMO  ·  COVER B",
            "x": 88,
            "y": 160,
            "size": 22,
            "max_width": 800,
            "bottom_limit": 210,
            "color": VERMILION,
        },
        {
            "text": "暗房里，观点先显影，\n文字后成页。",
            "x": 88,
            "y": 280,
            "size": 52,
            "max_width": 900,
            "bottom_limit": 560,
            "line_spacing": 1.25,
        },
        {
            "text": "EXPOSE  →  DEVELOP  →  FIX",
            "x": 120,
            "y": 1040,
            "size": 28,
            "max_width": 840,
            "bottom_limit": 1100,
            "color": PAPER,
        },
        {
            "text": "第二套封面结构，仅用于展示。",
            "x": 120,
            "y": 1128,
            "size": 24,
            "max_width": 840,
            "bottom_limit": 1200,
            "color": "#C8C0B4",
        },
    ]
    cover_b["folio"] = {"text": "DEMO", "x": 88, "y": 1348}
    pages.append(("02-cover-alt.png", cover_b))

    body1 = base_design("editorial-minimal")
    body1["text_blocks"] = [
        {
            "text": "DEMO  ·  01  内容为什么会断在半路",
            "x": 88,
            "y": 160,
            "size": 34,
            "max_width": 900,
            "bottom_limit": 240,
        },
        {
            "text": "这是一篇明确标记为 DEMO 的示例文章，只用来展示中文分页与排版。\n\n想法出现之后，审阅、成稿、标题、封面和排版常常彼此断开。作者把时间耗在格式上，观点反而来不及被检验。\n\nIdea to Visual 把这条链路收成一次暗房流程：先曝光观点，再显影文字，然后定影锁定。",
            "x": 88,
            "y": 280,
            "size": 30,
            "max_width": 900,
            "bottom_limit": 1260,
            "line_spacing": 1.48,
        },
    ]
    body1["folio"] = {"text": "01  /  DEMO", "x": 88, "y": 1348}
    pages.append(("03-editorial-01.png", body1))

    body2 = base_design("modern-technology")
    body2["text_blocks"] = [
        {
            "text": "DEMO  ·  02  锁定之后只做排版",
            "x": 88,
            "y": 200,
            "size": 34,
            "max_width": 900,
            "bottom_limit": 280,
        },
        {
            "text": "文章锁定后，正文不得被删改、总结或压缩。文字放不下，就增加页面。\n\n封面和内页使用同一画布。中文标题与正文由 render_pages.py 绘制，不交给图像模型写字。\n\n本页同样是 DEMO，用来展示另一套正文结构。",
            "x": 88,
            "y": 320,
            "size": 30,
            "max_width": 900,
            "bottom_limit": 1260,
            "line_spacing": 1.48,
        },
    ]
    body2["folio"] = {"text": "02  /  DEMO", "x": 88, "y": 1348}
    pages.append(("04-editorial-02.png", body2))

    visual = base_design("editorial-minimal")
    visual["shapes"] = [
        {"type": "rect", "box": [88, 280, 500, 620], "fill": "#161210"},
        {"type": "rect", "box": [540, 280, 992, 620], "fill": VERMILION},
        {"type": "rect", "box": [88, 660, 992, 664], "fill": INK},
        {"type": "rect", "box": [88, 980, 340, 984], "fill": VERMILION},
    ]
    visual["text_blocks"] = [
        {
            "text": "DEMO  ·  VISUAL COMPONENTS",
            "x": 88,
            "y": 160,
            "size": 22,
            "max_width": 900,
            "bottom_limit": 210,
            "color": FILM,
        },
        {
            "text": "01  EXPOSE",
            "x": 120,
            "y": 360,
            "size": 32,
            "max_width": 340,
            "bottom_limit": 420,
            "color": PAPER,
        },
        {
            "text": "审阅观点",
            "x": 120,
            "y": 430,
            "size": 24,
            "max_width": 340,
            "bottom_limit": 480,
            "color": "#C8C0B4",
        },
        {
            "text": "05  DRY",
            "x": 572,
            "y": 360,
            "size": 32,
            "max_width": 380,
            "bottom_limit": 420,
            "color": PAPER,
        },
        {
            "text": "校验并交付",
            "x": 572,
            "y": 430,
            "size": 24,
            "max_width": 380,
            "bottom_limit": 480,
            "color": PAPER,
        },
        {
            "text": "信息图由同一套排版引擎绘制：色块、编号、短句。它不是外部设计软件截图。",
            "x": 88,
            "y": 720,
            "size": 30,
            "max_width": 900,
            "bottom_limit": 940,
            "line_spacing": 1.45,
        },
        {
            "text": "WASH 阶段把标题、封面和内页收成同一画布。",
            "x": 88,
            "y": 1020,
            "size": 28,
            "max_width": 900,
            "bottom_limit": 1120,
        },
    ]
    visual["folio"] = {"text": "DEMO  /  GRID", "x": 88, "y": 1348}
    pages.append(("05-visual-component.png", visual))

    outputs: List[Path] = []
    for filename, design in pages:
        json_path = SRC / filename.replace(".png", ".json")
        out_path = SHOWCASE / filename
        write_json(json_path, design)
        run_cmd(
            [
                sys.executable,
                str(RENDER),
                "--design",
                str(json_path),
                "--output",
                str(out_path),
            ]
        )
        outputs.append(out_path)
    return outputs


def build_poster() -> Path:
    """Compose a DEMO Photo-to-Poster PNG with local panels.

    Returns:
        Poster path.

    Raises:
        ShowcaseError: On compose or validate failure.
    """
    photo = SRC / "demo-source.jpg"
    art = SRC / "demo-art-panel.png"
    poster = SHOWCASE / "06-photo-poster.png"
    make_demo_photo(photo)
    make_demo_art(art)
    run_cmd(
        [
            sys.executable,
            str(COMPOSE),
            "--photo",
            str(photo),
            "--art",
            str(art),
            "--output",
            str(poster),
            "--ratio-top",
            "0.5",
            "--caption",
            "DEMO",
        ]
    )
    run_cmd(
        [
            sys.executable,
            str(VALIDATE),
            str(poster),
        ]
    )
    return poster


def main() -> int:
    """CLI entry.

    Returns:
        Exit code.
    """
    try:
        outputs = build_pages()
        outputs.append(build_poster())
    except ShowcaseError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    for path in outputs:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
