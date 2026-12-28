#!/usr/bin/env python3
"""Write README SVG assets as UTF-8."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent

BANNER = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="700" viewBox="0 0 1600 700" role="img" aria-labelledby="bannerTitle bannerDesc">
  <title id="bannerTitle">Idea to Visual - Ideas develop in the darkroom</title>
  <desc id="bannerDesc">Editorial darkroom banner for Yihang Idea to Visual.</desc>
  <rect width="1600" height="700" fill="#F3EEE6"/>
  <rect x="1048" y="0" width="552" height="700" fill="#161210"/>
  <rect x="1040" y="0" width="8" height="700" fill="#D6451D"/>
  <g stroke="#DDD4C6" stroke-width="1">
    <line x1="80" y1="0" x2="80" y2="700"/>
    <line x1="320" y1="0" x2="320" y2="700"/>
    <line x1="560" y1="0" x2="560" y2="700"/>
    <line x1="800" y1="0" x2="800" y2="700"/>
    <line x1="0" y1="88" x2="1040" y2="88"/>
    <line x1="0" y1="612" x2="1040" y2="612"/>
  </g>
  <text x="80" y="58" fill="#8A847A" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="18" letter-spacing="4">YIHANG  /  AGENT SKILL  /  001</text>
  <text x="80" y="214" fill="#141210" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="108" font-weight="700" letter-spacing="-3">IDEA</text>
  <text x="80" y="328" fill="#141210" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="108" font-weight="700" letter-spacing="-3">TO</text>
  <text x="80" y="442" fill="#D6451D" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="108" font-weight="700" letter-spacing="-3">VISUAL</text>
  <text x="80" y="512" fill="#141210" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="28">让想法在暗房中显影。</text>
  <text x="80" y="552" fill="#5C574F" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="22">Ideas develop in the darkroom.</text>
  <text x="80" y="656" fill="#8A847A" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="16" letter-spacing="2.4">ONE INSTALLATION.  ONE CREATIVE PIPELINE.</text>
  <g fill="#2A241E">
    <rect x="1088" y="36" width="18" height="28"/>
    <rect x="1088" y="84" width="18" height="28"/>
    <rect x="1088" y="132" width="18" height="28"/>
    <rect x="1088" y="180" width="18" height="28"/>
    <rect x="1088" y="228" width="18" height="28"/>
    <rect x="1088" y="276" width="18" height="28"/>
    <rect x="1088" y="324" width="18" height="28"/>
    <rect x="1088" y="372" width="18" height="28"/>
    <rect x="1088" y="420" width="18" height="28"/>
    <rect x="1088" y="468" width="18" height="28"/>
    <rect x="1088" y="516" width="18" height="28"/>
    <rect x="1088" y="564" width="18" height="28"/>
    <rect x="1088" y="612" width="18" height="28"/>
    <rect x="1542" y="36" width="18" height="28"/>
    <rect x="1542" y="84" width="18" height="28"/>
    <rect x="1542" y="132" width="18" height="28"/>
    <rect x="1542" y="180" width="18" height="28"/>
    <rect x="1542" y="228" width="18" height="28"/>
    <rect x="1542" y="276" width="18" height="28"/>
    <rect x="1542" y="324" width="18" height="28"/>
    <rect x="1542" y="372" width="18" height="28"/>
    <rect x="1542" y="420" width="18" height="28"/>
    <rect x="1542" y="468" width="18" height="28"/>
    <rect x="1542" y="516" width="18" height="28"/>
    <rect x="1542" y="564" width="18" height="28"/>
    <rect x="1542" y="612" width="18" height="28"/>
  </g>
  <circle cx="1324" cy="268" r="118" fill="none" stroke="#D6451D" stroke-width="2"/>
  <circle cx="1324" cy="268" r="78" fill="none" stroke="#F3EEE6" stroke-width="1.5"/>
  <circle cx="1324" cy="268" r="28" fill="#D6451D"/>
  <line x1="1324" y1="118" x2="1324" y2="418" stroke="#3A332C" stroke-width="1"/>
  <line x1="1174" y1="268" x2="1474" y2="268" stroke="#3A332C" stroke-width="1"/>
  <text x="1148" y="500" fill="#F3EEE6" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="18" letter-spacing="3">EXPOSE</text>
  <text x="1148" y="532" fill="#8A847A" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="18" letter-spacing="3">DEVELOP</text>
  <text x="1148" y="564" fill="#8A847A" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="18" letter-spacing="3">FIX</text>
  <text x="1324" y="500" fill="#8A847A" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="18" letter-spacing="3">WASH</text>
  <text x="1324" y="532" fill="#8A847A" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="18" letter-spacing="3">DRY</text>
  <text x="1148" y="628" fill="#D6451D" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="14" letter-spacing="2">SAFELIGHT  /  3:4  /  TYPE</text>
</svg>
"""

WORKFLOW = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="600" viewBox="0 0 1600 600" role="img" aria-labelledby="flowTitle flowDesc">
  <title id="flowTitle">Darkroom workflow - EXPOSE DEVELOP FIX WASH DRY</title>
  <desc id="flowDesc">Five-stage editorial pipeline from thought review to export.</desc>
  <rect width="1600" height="600" fill="#F3EEE6"/>
  <rect x="0" y="0" width="1600" height="8" fill="#D6451D"/>
  <text x="64" y="64" fill="#8A847A" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="14" letter-spacing="3">03  /  THE DARKROOM</text>
  <text x="64" y="112" fill="#141210" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="36" font-weight="700">FIVE STATIONS. ONE PIPELINE.</text>
  <text x="64" y="148" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="18">从曝光观点，到干燥交付。</text>
  <path d="M120 292 H1480" stroke="#141210" stroke-width="2" fill="none"/>
  <g>
    <rect x="64" y="188" width="268" height="332" fill="#F3EEE6" stroke="#141210" stroke-width="1.5"/>
    <rect x="64" y="188" width="268" height="10" fill="#D6451D"/>
    <text x="84" y="236" fill="#D6451D" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="14" letter-spacing="2">01</text>
    <text x="84" y="278" fill="#141210" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="28" font-weight="700">EXPOSE</text>
    <text x="84" y="310" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="16">思想审阅</text>
    <line x1="84" y1="332" x2="312" y2="332" stroke="#DDD4C6"/>
    <text x="84" y="364" fill="#141210" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="15">Thought Reviewer</text>
    <text x="84" y="396" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="14">理解观点，多视角审阅。</text>
    <text x="84" y="420" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="14">可跳过，不强迫结论。</text>
    <circle cx="120" cy="292" r="7" fill="#D6451D"/>
  </g>
  <g>
    <rect x="360" y="228" width="268" height="332" fill="#161210"/>
    <text x="380" y="276" fill="#D6451D" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="14" letter-spacing="2">02</text>
    <text x="380" y="318" fill="#F3EEE6" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="28" font-weight="700">DEVELOP</text>
    <text x="380" y="350" fill="#C8C0B4" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="16">文章润色</text>
    <line x1="380" y1="372" x2="608" y2="372" stroke="#3A332C"/>
    <text x="380" y="404" fill="#F3EEE6" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="15">Content Refinement</text>
    <text x="380" y="436" fill="#C8C0B4" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="14">保留立场，把表达写清楚。</text>
    <text x="380" y="460" fill="#C8C0B4" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="14">确认后进入锁定。</text>
    <circle cx="416" cy="292" r="7" fill="#F3EEE6"/>
  </g>
  <g>
    <rect x="656" y="188" width="268" height="332" fill="#F3EEE6" stroke="#141210" stroke-width="1.5"/>
    <rect x="656" y="188" width="10" height="332" fill="#D6451D"/>
    <text x="684" y="236" fill="#D6451D" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="14" letter-spacing="2">03</text>
    <text x="684" y="278" fill="#141210" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="28" font-weight="700">FIX</text>
    <text x="684" y="310" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="16">文章锁定</text>
    <line x1="684" y1="332" x2="904" y2="332" stroke="#DDD4C6"/>
    <text x="684" y="364" fill="#141210" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="15">Article Lock</text>
    <text x="684" y="396" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="14">原文完整性保护。</text>
    <text x="684" y="420" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="14">禁止擅自删改与总结。</text>
    <circle cx="712" cy="292" r="7" fill="#D6451D"/>
  </g>
  <g>
    <rect x="952" y="228" width="268" height="332" fill="#F3EEE6" stroke="#141210" stroke-width="1.5"/>
    <text x="972" y="276" fill="#D6451D" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="14" letter-spacing="2">04</text>
    <text x="972" y="318" fill="#141210" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="28" font-weight="700">WASH</text>
    <text x="972" y="350" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="16">封面与图文</text>
    <line x1="972" y1="372" x2="1200" y2="372" stroke="#DDD4C6"/>
    <text x="972" y="404" fill="#141210" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="15">Cover and Editorial</text>
    <text x="972" y="436" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="14">标题、封面、语义分页。</text>
    <text x="972" y="460" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="14">中文只由 Pillow 排版。</text>
    <circle cx="1008" cy="292" r="7" fill="#141210"/>
  </g>
  <g>
    <rect x="1248" y="188" width="288" height="332" fill="#F3EEE6" stroke="#141210" stroke-width="1.5"/>
    <rect x="1248" y="510" width="288" height="10" fill="#D6451D"/>
    <text x="1268" y="236" fill="#D6451D" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="14" letter-spacing="2">05</text>
    <text x="1268" y="278" fill="#141210" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="28" font-weight="700">DRY</text>
    <text x="1268" y="310" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="16">审核与交付</text>
    <line x1="1268" y1="332" x2="1516" y2="332" stroke="#DDD4C6"/>
    <text x="1268" y="364" fill="#141210" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="15">Review and Export</text>
    <text x="1268" y="396" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="14">质检、顺序 PNG、ZIP。</text>
    <text x="1268" y="420" fill="#5C574F" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="14">状态可恢复，阶段不跳过。</text>
    <circle cx="1304" cy="292" r="7" fill="#D6451D"/>
  </g>
</svg>
"""

STRIP = """<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="220" viewBox="0 0 1600 220" role="img" aria-labelledby="capTitle">
  <title id="capTitle">Think, write, art direct, compose, export</title>
  <rect width="1600" height="220" fill="#161210"/>
  <g font-family="Helvetica Neue, Helvetica, Arial, sans-serif">
    <text x="48" y="58" fill="#D6451D" font-size="13" letter-spacing="2">01</text>
    <text x="48" y="96" fill="#F3EEE6" font-size="26" font-weight="700">THINK</text>
    <text x="48" y="128" fill="#C8C0B4" font-size="14">Thought Reviewer</text>
    <text x="48" y="168" fill="#C8C0B4" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="13">理解思想，审阅观点。</text>
    <text x="360" y="58" fill="#D6451D" font-size="13" letter-spacing="2">02</text>
    <text x="360" y="96" fill="#F3EEE6" font-size="26" font-weight="700">WRITE</text>
    <text x="360" y="128" fill="#C8C0B4" font-size="14">Content Refinement</text>
    <text x="360" y="168" fill="#C8C0B4" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="13">保留立场，优化表达。</text>
    <text x="672" y="58" fill="#D6451D" font-size="13" letter-spacing="2">03</text>
    <text x="672" y="96" fill="#F3EEE6" font-size="26" font-weight="700">ART DIRECT</text>
    <text x="672" y="128" fill="#C8C0B4" font-size="14">Cover Design</text>
    <text x="672" y="168" fill="#C8C0B4" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="13">从视觉概念到封面。</text>
    <text x="1008" y="58" fill="#D6451D" font-size="13" letter-spacing="2">04</text>
    <text x="1008" y="96" fill="#F3EEE6" font-size="26" font-weight="700">COMPOSE</text>
    <text x="1008" y="128" fill="#C8C0B4" font-size="14">Editorial Design</text>
    <text x="1008" y="168" fill="#C8C0B4" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="13">语义分页，中文排版。</text>
    <text x="1320" y="58" fill="#D6451D" font-size="13" letter-spacing="2">05</text>
    <text x="1320" y="96" fill="#F3EEE6" font-size="26" font-weight="700">EXPORT</text>
    <text x="1320" y="128" fill="#C8C0B4" font-size="14">Production</text>
    <text x="1320" y="168" fill="#C8C0B4" font-family="PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif" font-size="13">校验、版本、ZIP。</text>
  </g>
  <g stroke="#3A332C" stroke-width="1">
    <line x1="328" y1="36" x2="328" y2="184"/>
    <line x1="640" y1="36" x2="640" y2="184"/>
    <line x1="976" y1="36" x2="976" y2="184"/>
    <line x1="1288" y1="36" x2="1288" y2="184"/>
  </g>
</svg>
"""


def main() -> None:
    """Write UTF-8 SVG files."""
    (ROOT / "readme-banner.svg").write_text(BANNER, encoding="utf-8")
    (ROOT / "darkroom-workflow.svg").write_text(WORKFLOW, encoding="utf-8")
    (ROOT / "capability-strip.svg").write_text(STRIP, encoding="utf-8")


if __name__ == "__main__":
    main()
