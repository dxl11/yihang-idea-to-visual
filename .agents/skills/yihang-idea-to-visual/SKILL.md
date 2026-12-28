---
name: yihang-idea-to-visual
description: >-
  Turns a raw idea into a branded social-media image carousel (cover + body PNGs + ZIP),
  and can run Photo-to-Poster (photo-driven 3:4 art posters). Runs Thought Reviewer before
  polish, then guides article editing, titles, cover, editorial pagination, review, and
  export while protecting locked article text. Use when the user mentions Idea to Visual,
  yihang-idea-to-visual, Thought Reviewer, Photo-to-Poster, 照片海报, 思想审阅, 图文创作,
  封面设计, 小红书轮播, carousel PNG export, or wants notes turned into publishable visuals.
license: MIT
compatibility: Requires Python 3.10+ with Pillow for local PNG rendering; optional host image-generation tools when available.
metadata:
  author: yihang
  version: "1.3.3"
  product: Idea to Visual
  product_alias: Yihang Idea to Visual
---

# Yihang Idea to Visual

Single Agent Skill. Not an agent team, MCP server, or web app.

**Product name:** Idea to Visual (Yihang Idea to Visual)  
**Skill id / folder:** `yihang-idea-to-visual`

Core promise: the user focuses on thinking and expression; this skill handles thought review, editing, design, layout, and packaging.

## When to use

- User provides raw notes, drafts, voice transcripts, or scattered opinions and wants publishable carousel graphics.
- User asks to pressure-test an idea before writing (Thought Reviewer / 思想审阅).
- User uploads photos for artistic 3:4 posters (Photo-to-Poster / 照片艺术海报).
- User asks for cover + multi-page editorial PNGs for one social platform.
- User wants personal-brand visual consistency across a post.

## Hard constraints

1. One skill owns the full workflow end-to-end. Thought Reviewer is an **internal module**, not a separate skill or agent.
2. Never invent author experiences, fake data, or reverse the author's stance.
3. After article lock, never rewrite, summarize, compress, delete, or invent body text. Layout-only changes are allowed.
4. One platform and one canvas size per project. Do not auto-export multi-size packs.
5. Do not auto-advance stages. Ask after each lock.
6. Do not pretend image APIs exist. Use host tools if present; otherwise use programmatic/template rendering and state the limit.
7. Never send full Chinese article text to an image model for typography. Render text with `scripts/render_pages.py` (Pillow).
8. Private project data lives under `.idea-to-visual/projects/` (gitignored). Never write private content into public skill asset folders.
9. Unknown-license reference images: internal analysis only, never treat as redistributable.
10. Do not invent citations or ship copyrighted full books in the public repo. Prefer method cards; mark unverified claims as uncertain.
11. Thought Reviewer may be **skipped** when the user asks to go straight to polish. Never force multi-round debate.
12. Photo-to-Poster: **one photo → one poster**; never collage/grid/merge photos; top band uses real source pixels; default canvas 1080×1440 (3:4).
13. Cover **and** body share one background-plate policy. User uploaded a photo → offer **original plate + processed plate** (both). No upload → **default processed plate only**, never a fake original. Prompt processing stays optional-on-capability: if the host has an image tool, use it; if not, disclose, use local plates, and continue. See [photo-background.md](references/photo-background.md).

## Progressive references

Load only what the current stage needs:

| Stage need | Read |
|---|---|
| Thought review | [references/thought-reviewer.md](references/thought-reviewer.md) |
| Thinking methods | [references/thinking-frameworks.md](references/thinking-frameworks.md) |
| Photo-to-Poster | [references/photo-to-poster.md](references/photo-to-poster.md) |
| User photo → page background | [references/photo-background.md](references/photo-background.md) |
| Article editing | [references/content-editing.md](references/content-editing.md) |
| Titles | [references/title-generation.md](references/title-generation.md) |
| Platform / size | [references/platform-profiles.md](references/platform-profiles.md) |
| Cover design | [references/cover-design.md](references/cover-design.md) |
| Body editorial design | [references/editorial-design.md](references/editorial-design.md) |
| Brand layers | [references/brand-identity.md](references/brand-identity.md) |
| Visual library | [references/reference-library.md](references/reference-library.md) |
| State machine | [references/state-machine.md](references/state-machine.md) |
| Review / revisions | [references/review-and-revision.md](references/review-and-revision.md) |
| QA / ZIP export | [references/quality-and-export.md](references/quality-and-export.md) |

Schemas: [schemas/](schemas/) · Scripts: [scripts/](scripts/) · Assets: [assets/](assets/)

## Project persistence

Create/continue projects under:

```text
.idea-to-visual/projects/<project-name>/
  state.json
  source/original-idea.md
  thought/review-report.md | dialogue.md | deepened-idea.md
  content/article-draft.md | final-article.md | title.md
  design/platform.json | cover-profile.json | editorial-profile.json | brand-snapshot.json
  previews/cover/ | editorial/
  pages/page-manifest.json
  output/cover/ | pages/
  export/final-export.zip
  history/versions.json | operations.jsonl | articles/
```

Copy structure from [assets/templates/project-template/](assets/templates/project-template/) or run `scripts/project_state_machine.py --project <dir> init`.

### Stage status values

Use exactly one primary status in `state.json`:

`thought_review` → `thought_ready` → `article_review` → `article_locked` → `title_review` → `title_locked` → `platform_selected` → `cover_preview` → `cover_locked` → `editorial_preview` → `editorial_locked` → `pages_generated` → `review` → `finalized` → `exported`

Rules:
- Mutate status only via `scripts/project_state_machine.py`. Details: [references/state-machine.md](references/state-machine.md).
- User confirmation required before status advances.
- Do not skip unconfirmed stages **except** Thought Reviewer when the user explicitly skips it (`thought_review` → `article_review`).
- New chats must read `state.json` and resume (`recover` if the file is corrupt).
- Article lock writes SHA-256 + version; silent overwrite is forbidden. Edits create a new version; warn that title/cover/editorial may need re-confirmation.
- Page revisions keep history; do not wipe prior outputs.

## Workflow overview

```text
STEP 00 Thought Review → STEP 01 Article → STEP 02 Title → STEP 03 Cover → STEP 04 Editorial → STEP 05 Review → STEP 06 Export
```

### STEP 00 — Thought Reviewer（思想审阅）

Run **before** article polish unless the user skips.

1. Save raw input to `source/original-idea.md`; set status `thought_review`.
2. Load [references/thought-reviewer.md](references/thought-reviewer.md). Retrieve only relevant cards from [assets/thought-library/](assets/thought-library/) via `catalog.json` / `scripts/build_thought_index.py`.
3. Confirm understanding first; then review with up to six internal lenses and eight qualitative dimensions (no fake precision scores).
4. Hold multi-turn dialogue: **one** key question per turn; update understanding from user replies; never pressure the user to adopt AI conclusions.
5. Modes: `standard` (default) / `deep_critique` / `light`. Write artifacts under `thought/` as useful.
6. On user confirmation: set `thought_ready`, ask whether to enter STEP 01. On explicit skip: jump to `article_review`.

Details: [references/thought-reviewer.md](references/thought-reviewer.md) · Methods: [references/thinking-frameworks.md](references/thinking-frameworks.md)

### STEP 01 — Thought organization & article polish

1. Start from deepened idea (`thought/deepened-idea.md` if present) or the raw idea if review was skipped.
2. Edit for clarity while preserving the author's voice.
3. Iterate on user feedback from the **current** draft (do not restart from scratch each turn).
4. On confirmation: write `content/final-article.md`, append history, set `article_locked`, ask to enter STEP 02.

Forbidden: fabricated stories/data, stance reversal, engagement-driven distortion.

Details: [references/content-editing.md](references/content-editing.md)

### STEP 02 — Title creation

1. Use **only** the locked article as source.
2. Offer **5 distinctly different** titles (viewpoint / reflective / question / viral / suspense — adapt labels to content).
3. Do not produce near-duplicate paraphrases.
4. On confirmation: save `content/title.md`, lock, ask to enter cover design.

Details: [references/title-generation.md](references/title-generation.md)

### STEP 03 — Cover design（素材驱动）

1. Select **one** platform; load [assets/platform-profiles/profiles.json](assets/platform-profiles/profiles.json). Prefer live verification of sizes when network is available; never claim unverified sizes are official.
2. Ask at most **3** visual questions that change direction; skip known facts; use defaults for non-critical gaps.
3. **Retrieve then load** built-in visuals via `scripts/retrieve_cover_references.py` + [catalog.json](assets/visual-reference-library/catalog.json). Modes: `empty` / `no_match` / `matched`. Path-in-prompt ≠ loaded. When `matched`, pass verified absolute paths into the host image tool’s native reference input (e.g. `reference_image_paths`); never invent refs.
4. Analyze theme + brand kit + **pixel-level** design language of loaded refs (or disclose no-ref branch).
5. Propose **3 structurally distinct** cover directions (not recolors). Each logs REF-ids used + borrowed language. Content-driven styles; keep the three-direction mechanism.
6. Produce three full cover previews; iterate; lock cover; ask before STEP 04. Do not alter locked article/title.
7. Background plates (`scripts/prepare_photo_background.py`): if the user uploaded a photo, cover and body use it — produce **original** and **processed** variants. If not, generate the default processed plate only (no original variant). If the host has an image tool, run recipe processing; if not or if generation fails, disclose, keep local plates, and still produce cover previews with `render_pages.py`.

Image generation: host tool for illustration/background **with** real refs when matched; user photos follow the photo-background pipeline. Missing image tools must not block cover previews, body pages, QA, or ZIP. Always composite final title/author text via `scripts/render_pages.py`. Brief: [assets/templates/cover-prompts/cover-generation.md](assets/templates/cover-prompts/cover-generation.md).

Details: [references/cover-design.md](references/cover-design.md), [references/reference-library.md](references/reference-library.md), [references/brand-identity.md](references/brand-identity.md)

### STEP 04 — Editorial design (content protection max priority)

Locked article text is immutable except layout.

Allowed: re-pagination, paragraph layout, line breaks, type size, visual emphasis of existing words.  
Forbidden: sentence edits, deletion, summarization, compression, stance change, new claims.  
If text does not fit → **add pages**, never cut copy.

Process:
1. Paginate by semantic units (no fixed page count).
2. Background plates: uploaded photo → original + processed for **cover and body**; no photo → default processed only. Prompt-process when the host can generate; otherwise disclose and typeset on local plates. Typeset with `render_pages.py` on the chosen plate.
3. Check built-in visual library `catalog.json` again. Empty catalog → skip; otherwise retrieve theme-relevant refs only. Never pretend assets exist.
4. Choose visual strategy from topic (tech / business / reflection / knowledge / story / data). Not every page needs imagery.
5. Preview **three** distinct editorial styles on a representative page; user picks one. Keep this three-style mechanism unchanged.
6. Build Design Profile (fonts, colors, margins, grid, folio, signature). Cover and body styles may differ but must stay brand-coherent.
7. Generate full set via page JSON + `scripts/render_pages.py`. Record contiguous text fragments in `page-manifest.json` for integrity checks.

Templates: `editorial-minimal`, `modern-technology`, `artistic-journal` (see [assets/templates/editorial-layouts/](assets/templates/editorial-layouts/)).

Details: [references/editorial-design.md](references/editorial-design.md), [references/reference-library.md](references/reference-library.md)

### STEP 05 — Holistic review & local edits

1. Build a contact sheet / thumbnails of all pages (`scripts/create_contact_sheet.py` when helpful).
2. Support single-page, multi-page, or global visual edits with matching blast radius.
3. If a request would change locked article wording → stop, warn, and require returning to STEP 01 for a new article version.
4. Version every revision under `history/`.

Details: [references/review-and-revision.md](references/review-and-revision.md)

### STEP 06 — QA & delivery

Run:

```bash
python scripts/validate_project.py --project <path>
python scripts/package_export.py --project <path>
```

Deliver:

```text
<project-name>/
  00-cover.png
  01-page.png
  02-page.png
  ...
  final-export.zip
```

Checks must cover existence, openability, size/aspect, mojibake, overflow, **exact article integrity** (concatenated page fragments == locked article), folio continuity, brand coherence, ZIP test. Failures cannot be marked final.

Details: [references/quality-and-export.md](references/quality-and-export.md)

## MODULE — Photo-to-Poster（照片艺术海报）

Alternate path when the user uploads photos for art posters (does **not** replace the carousel STEPs above).

1. Inspect each photo (`scripts/photo_to_poster/inspect_photo.py`); host vision adds subject notes.
2. Recommend 3 of 12 styles from [assets/photo-to-poster/prompt-catalog.json](assets/photo-to-poster/prompt-catalog.json); user picks apply-all or per-photo.
3. For **each** photo separately: combine [base-prompt.md](assets/photo-to-poster/prompts/base-prompt.md) + recipe; generate art with host image tool if available (disclose if not); never batch multiple photos into one generation call. Missing image tools block only poster art composition, not carousel typesetting.
4. Compose with `compose_poster.py` — top = original pixels, bottom = art; ratio from catalog.
5. Validate + export ZIP (`validate_poster.py`, `export_posters.py`). Local output under `.idea-to-visual/photo-to-poster-output/` (gitignored).

Details: [references/photo-to-poster.md](references/photo-to-poster.md)

## Helper scripts

Run from skill root `.agents/skills/yihang-idea-to-visual/` (or pass absolute paths).

| Script | Purpose |
|---|---|
| `scripts/build_thought_index.py` | Scan thought library → incremental `catalog.json` |
| `scripts/build_reference_index.py` | Scan visual library → incremental `catalog.json` |
| `scripts/retrieve_cover_references.py` | STEP 03: retrieve + verify openable cover refs |
| `scripts/prepare_photo_background.py` | User photo → background job + local plates (must run before typesetting) |
| `scripts/create_contact_sheet.py` | Thumbnail contact sheets with IDs |
| `scripts/render_pages.py` | JSON layout → PNG (text + shapes + images) |
| `scripts/validate_project.py` | Integrity / size / mapping QA |
| `scripts/package_export.py` | Ordered PNGs + ZIP + manifest |
| `scripts/photo_to_poster/inspect_photo.py` | Technical inspect of one source photo |
| `scripts/photo_to_poster/compose_poster.py` | Compose top photo + bottom art → 3:4 PNG |
| `scripts/photo_to_poster/validate_poster.py` | Size / aspect / openability QA |
| `scripts/photo_to_poster/export_posters.py` | Independent PNGs → ZIP + manifest |

Each script supports `--help`.

## Brand layers (do not conflate)

1. **Long-term brand identity** — stable kit in brand-kit (or user private path).
2. **Personal visual preferences** — lasting taste; update only with explicit user consent after a project.
3. **Project design profile** — per-work variation.

Missing brand name/logo must not block creation; use neutral untitled design.

Details: [references/brand-identity.md](references/brand-identity.md)

## Fonts

- Use installed, redistributable-allowed fonts via configured paths.
- Missing CJK font → clear error; never silently emit garbled glyphs.
- Do not download/bundle commercial fonts into the repo.

## Capability boundary

| Capability | Behavior |
|---|---|
| Thought review / dialogue | Always available (skippable) |
| Text editing / titles / planning | Always available |
| Precise Chinese typography | `render_pages.py` + system fonts |
| Illustration / photo generation | Only if host agent exposes a real image tool |
| No image tool | Local/programmatic plates; disclose limit; continue cover, body, QA, ZIP |
| Network size / fact checks | Prefer live sources when online; otherwise label uncertainty |
| Thought library retrieval | Method cards + catalog; never fabricate page citations |
| Photo-to-Poster | Available; art generation only if host image tool exists; compose/validate always local |

## Resume checklist

On every turn after the first:
1. Locate project path / `state.json`; run state-machine `get` or `recover`.
2. Confirm locked artifacts still exist, including `article_sha256` when the article is locked.
3. Continue from the current status only.
4. Refuse stage skips without user confirmation (Thought Reviewer skip is allowed when explicit).
