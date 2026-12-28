# Changelog

All notable changes to **Idea to Visual** / Skill `yihang-idea-to-visual` are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.3.3] — 2026-12-28

### Changed
- README redesigned as a bilingual darkroom-editorial product page, with SVG brand assets and DEMO showcase renders from the project engines.
- Keep prompt-based photo processing when the host has an image tool.
- If the host cannot generate, or generation fails, write local plates and continue cover/body typesetting, QA, and ZIP. Local plates are never labeled as prompt-processed.

## [1.3.2] — 2026-12-28

### Added
- Cover and body share a background-plate policy via `prepare_photo_background.py` and photo-background prompts.
- User upload → **original + processed** plates (both). No upload → **default processed only**, never a fake original.

## [1.3.1] — 2026-11-09

### Changed
- STEP 03 cover flow is asset-driven: retrieve → verify openable images → pass native image references into the host image tool when matched; disclose empty / no-match branches honestly.
- `references/cover-design.md` and `reference-library.md` document STEP03-A…G; path-in-prompt alone is forbidden as “loaded”.

### Added
- `scripts/retrieve_cover_references.py` with modes `empty` / `matched` / `no_match`.
- `assets/templates/cover-prompts/cover-generation.md`.
- Optional catalog analysis fields: `visual_hierarchy`, `whitespace_notes`, `graphic_language`, `use_cases`.
- Tests in `tests/test_cover_references.py`.

## [1.3.0] — 2026-11-06

### Added
- Photo-to-Poster module: 12 style recipes, base prompt, `prompt-catalog.json`, compose/inspect/validate/export scripts.
- One-photo-one-poster hard rules; top band uses original pixels via Pillow; default 1080×1440 (3:4).
- Bilingual README section 8.5 and `references/photo-to-poster.md`.

## [1.2.2] — 2026-11-05

### Changed
- Visual reference library reset to an empty framework: category folders with `.gitkeep`, empty `catalog.json` (`total_assets: 0`), no shipped demo rasters.
- Cover/editorial stages skip library retrieval when the catalog is empty; three-direction / three-style design mechanics unchanged.

### Added
- Categories `cover-design`, `carousel-layout`, `color-palettes`.
- `assets` field synced with legacy `items` in the visual catalog indexer.

## [1.2.1] — 2026-11-04

### Changed
- Redesigned bilingual GitHub README under Darkroom Safelight Bay art direction: custom banner, timer-card install lead, station→workflow mapping; install commands unchanged.

### Added
- `docs/assets/readme-banner.png`, `PRODUCT.md`, `DESIGN.md`.

## [1.2.0] — 2026-11-04

### Added
- Thought Reviewer (STEP 00) inside the existing skill: six lenses, eight qualitative dimensions, dialogue rules, and three modes (`standard` / `deep_critique` / `light`).
- Progressive references: `thought-reviewer.md`, `thinking-frameworks.md`.
- Thought Library under `assets/thought-library/` with curated method cards, demo citation note, and `scripts/build_thought_index.py`.
- Project statuses `thought_review` / `thought_ready`, optional `thought_mode` / `thought_skipped`, and `thought/` artifacts in the project template.
- Acceptance fixtures and automated tests for Thought Reviewer wiring, indexing, skip path docs, and citation metadata.
- Bilingual README section documenting Thought Reviewer, dialogue, modes, private library maintenance, and copyright rules.

### Changed
- Workflow now starts with optional thought review before article polish; existing stages 01–06 remain intact.
- Skill metadata version bumped to 1.2.0.

## [1.1.0] — 2026-03-25

### Added
- Official one-command install docs via Vercel Skills CLI (`npx skills`).
- Bilingual install / update / uninstall / verify sections aligned with https://github.com/dxl11/yihang-idea-to-visual.
- CI checks for install command consistency, README bilingual presence, and private/sensitive path safeguards.

### Changed
- Canonical GitHub repository URL set to `https://github.com/dxl11/yihang-idea-to-visual`.
- README section order reorganized for distribution and onboarding.

## [1.0.0] — 2026-03-25

### Added
- Single Agent Skill `yihang-idea-to-visual` with six-stage creative workflow.
- Progressive-disclosure references for editing, titles, platforms, cover/editorial design, brand identity, review, and export.
- Helper scripts: reference index, contact sheet, page renderer, project validator, ZIP exporter.
- JSON Schemas for brand profile, project state, design profile, and page manifest.
- Visual reference library directory layout with catalog sample and original demo SVGs.
- Platform profiles for Xiaohongshu, WeChat, Douyin, Weibo, Instagram, LinkedIn, and custom sizes.
- Bilingual README (`README.md` / `README.en.md`), MIT LICENSE, ASSET-LICENSES, CONTRIBUTING.
- GitHub Actions validation workflow and automated tests for skill structure, text integrity, rendering, and export.

### Notes
- Image generation depends on tools available in the host agent environment; this skill does not ship an image API.
- Private user projects should live under `.idea-to-visual/projects/` and remain gitignored.
