<p align="center">
  <img src="docs/assets/readme-banner.svg" alt="Idea to Visual — Ideas develop in the darkroom" width="100%" />
</p>

<p align="center">
  English ·
  <a href="README.md">简体中文</a>
  ·
  <a href="https://github.com/dxl11/yihang-idea-to-visual">GitHub</a>
  ·
  <a href="https://agentskills.io/specification">Agent Skills</a>
</p>

<p align="center">
  Agent Skill · Cursor · Python 3.10+ · Pillow 10+
</p>

---

## 01 — HERO

**Yihang Idea to Visual** is an Agent Skills-standard creative skill. It takes a raw idea through thought review, article polish, titles, cover design, editorial layout, and QA, then delivers publishable images and a ZIP.

Brand line: **ideas develop in the darkroom.**  
Stations: `EXPOSE → DEVELOP → FIX → WASH → DRY`.

This repository ships **one** skill (`yihang-idea-to-visual`) — not an autonomous agent, multi-agent crew, MCP server, or web app. Thought Reviewer is an internal module.

**Install now (Cursor project scope)**

```bash
npx skills add dxl11/yihang-idea-to-visual --skill yihang-idea-to-visual -a cursor
```

Node.js **22.20+** · Do not manually copy `SKILL.md`  
Add `-g` for a global install. Add `-y` for non-interactive CI. Full notes: [09 — INSTALLATION](#09--installation).

Canonical entry: `.agents/skills/yihang-idea-to-visual/SKILL.md`

---

## 02 — THE IDEA

Carousel production often breaks mid-pipeline: the claim is still unclear, the article has already been rewritten, and title, cover, pagination, and export never meet.

Idea to Visual folds that chain into one darkroom pass. You stay with thinking and voice. The skill owns review, editing, design, typography, and delivery.

<table>
  <tr>
    <td width="20%"><strong>THINK</strong><br/>Read the claim. Review the idea.</td>
    <td width="20%"><strong>WRITE</strong><br/>Keep the stance. Clarify the prose.</td>
    <td width="20%"><strong>ART DIRECT</strong><br/>Move from visual concept to cover.</td>
    <td width="20%"><strong>COMPOSE</strong><br/>Paginate by meaning. Set Chinese type precisely.</td>
    <td width="20%"><strong>EXPORT</strong><br/>Validate, version, and ship a ZIP.</td>
  </tr>
</table>

<p align="center">
  <img src="docs/assets/capability-strip.svg" alt="THINK WRITE ART DIRECT COMPOSE EXPORT" width="100%" />
</p>

Built for creators, researchers, and operators who publish branded carousels. Each project uses one platform and one canvas size.

---

## 03 — THE DARKROOM

<p align="center">
  <img src="docs/assets/darkroom-workflow.svg" alt="EXPOSE DEVELOP FIX WASH DRY" width="100%" />
</p>

| Station | Stage | What you get |
|---|---|---|
| **01 EXPOSE** | Thought Reviewer | Claim understood, pressure-tested, skippable |
| **02 DEVELOP** | Article polish | Stance preserved, language clarified |
| **03 FIX** | Article lock | Exact text integrity — no silent rewrite |
| **04 WASH** | Title · Cover · Editorial | One platform, one canvas size |
| **05 DRY** | Review · Export | `00-cover.png` … + `final-export.zip` |

---

## 04 — THE WORKS

Every page below was produced by this repository’s render engines and is marked **DEMO**. The sample article is not a real user manuscript. The Photo-to-Poster sample uses a local Pillow art panel and `compose_poster.py`. It demonstrates composition, not a host image-model generation.

<table>
  <tr>
    <td width="50%">
      <img src="docs/assets/showcase/01-cover.png" alt="DEMO cover design" width="100%" /><br/>
      <strong>01 COVER DESIGN</strong><br/>Cover layout · <code>render_pages.py</code>
    </td>
    <td width="50%">
      <img src="docs/assets/showcase/02-cover-alt.png" alt="DEMO alternate cover" width="100%" /><br/>
      <strong>01 COVER DESIGN</strong><br/>Second cover structure · <code>render_pages.py</code>
    </td>
  </tr>
  <tr>
    <td>
      <img src="docs/assets/showcase/03-editorial-01.png" alt="DEMO editorial page 1" width="100%" /><br/>
      <strong>02 EDITORIAL DESIGN</strong><br/>Pagination and Chinese typography
    </td>
    <td>
      <img src="docs/assets/showcase/04-editorial-02.png" alt="DEMO editorial page 2" width="100%" /><br/>
      <strong>02 EDITORIAL DESIGN</strong><br/>After lock, layout only — no copy cuts
    </td>
  </tr>
  <tr>
    <td>
      <img src="docs/assets/showcase/06-photo-poster.png" alt="DEMO photo to poster" width="100%" /><br/>
      <strong>03 PHOTO TO POSTER</strong><br/>Source pixels on top, art panel below · <code>compose_poster.py</code>
    </td>
    <td>
      <img src="docs/assets/showcase/05-visual-component.png" alt="DEMO visual components" width="100%" /><br/>
      <strong>04 VISUAL COMPONENTS</strong><br/>Infographic structure · <code>render_pages.py</code>
    </td>
  </tr>
</table>

Rebuild the DEMO set:

```bash
python docs/assets/showcase/build_showcase.py
```

---

## 05 — THE WORKFLOW

Seven gated stages. Do not skip an unconfirmed stage. Thought Reviewer may be skipped when the user explicitly asks. New chats resume from project `state.json`. Status changes go through `scripts/project_state_machine.py`.

0. **STEP 00 — Thought Reviewer** — Understand the claim, multi-lens review, optional dialogue.  
1. **STEP 01 — Thought organization & polish** — Preserve stance and voice; lock on confirmation.  
2. **STEP 02 — Titles** — Offer five different directions from the locked article.  
3. **STEP 03 — Cover** — Pick one platform; ask at most three visual questions; retrieve and actually load the visual library; disclose an empty library; then three structurally distinct covers; CJK titles via `render_pages.py`.  
4. **STEP 04 — Editorial** — Semantic pagination; three body-style previews; add pages instead of cutting copy.  
5. **STEP 05 — Review** — Thumbnails and local edits; copy changes return to the article stage.  
6. **STEP 06 — QA & delivery** — Emit `00-cover.png`, `01-page.png`, … and `final-export.zip`.

Background-plate policy: if the user uploads a photo, cover and body share it, with both an original plate and a processed plate. If nothing is uploaded, only the default processed plate is made. Use prompt processing when the host can generate images. If it cannot, or generation fails, disclose the limit, fall back to local plates, and continue typesetting, QA, and ZIP. Never call a local plate a prompt-processed result.

---

## 06 — THOUGHT REVIEWER

> **EXPOSE** — before polish, let the claim develop under safelight.

Many ideas are not yet clear enough to polish. Thought Reviewer understands the real claim first, then reviews it from multiple lenses.

### Six review lenses

1. Philosophical thinking  
2. Logical analysis  
3. Critical thinking  
4. Domain expertise (selected dynamically; not every domain every time)  
5. Creative thinking  
6. Ordinary-reader perspective  

### Eight qualitative dimensions

Clarity, depth, logical rigor, evidential support, distinctiveness, counterargument stress-test, practical value, and expression potential.  
Labels: strong / worth strengthening / critical issue / worth exploring further / no outstanding issue found. No fake precision scores.

### Dialogue mechanism

- Prefer **one** key question per turn and wait for the author’s judgment  
- Update the review from new answers  
- The author may keep the original stance  
- The author may end review anytime, or ask to enter article polish  

### Three modes

| Mode | Behavior |
|---|---|
| Standard (default) | Affirm valuable observations, then gaps and directions |
| Deep critique | When requested: argument, evidence, assumptions, strongest counter |
| Light | Core claim + one highlight + one question |

### Thought library

Path: `.agents/skills/yihang-idea-to-visual/assets/thought-library/`

- Curated method cards  
- Index with `scripts/build_thought_index.py` → `catalog.json`  
- Keep private expert materials under `private/` (gitignored)  
- Separate source wording from AI paraphrase; record author / title / section / page; never invent citations  
- Do not commit copyrighted full books to the public repository  

See [thought-library/README.md](.agents/skills/yihang-idea-to-visual/assets/thought-library/README.md) and [thought-reviewer.md](.agents/skills/yihang-idea-to-visual/references/thought-reviewer.md).

---

## 07 — VISUAL SYSTEM

### Visual reference library

Path: `.agents/skills/yihang-idea-to-visual/assets/visual-reference-library/`

The library is currently **empty**: category folders and an empty `catalog.json` (`total_assets: 0`).

- Cover STEP 03 must run `retrieve_cover_references.py`.  
- Empty → disclose that no image references exist; continue with brand rules only.  
- Matched → pass verified absolute paths into the host image tool’s native reference input. A path in the prompt is not a loaded image.  
- Never pretend assets exist before upload.

To add assets later: place files in category folders, record source / author / license, then run `build_reference_index.py --full`. Keep private or unknown-license files under `private/`.

Scripts: `build_reference_index.py` · `retrieve_cover_references.py` · `create_contact_sheet.py`

### Three brand layers

1. **Long-term brand identity**  
2. **Personal visual preferences** — update only with explicit consent  
3. **Project design profile**

Sample: [brand-profile.sample.json](.agents/skills/yihang-idea-to-visual/assets/brand-kit/brand-profile.sample.json)  
Real logos and preferences belong in `assets/brand-kit/private/`. Missing brand names stay neutral.

---

## 08 — PHOTO TO POSTER

Upload one or more photos and make independent vertical posters from 12 recipes. Default canvas: **1080×1440 / 3:4**.

Hard rules: one photo, one poster; no collage, grid, or merge; the top band uses source pixels; the bottom band is generated art; even with a shared style, each photo is a separate generation job.

Flow: inspect → recommend 3 styles → user picks → generate and compose one by one → single regenerate without touching others → ZIP.

<details>
<summary>12 recipes</summary>

| ID | Name |
|---|---|
| `01-minimal-abstract` | Minimal Abstract |
| `02-linocut-travel` | Linocut Travel |
| `03-raster-distortion` | Raster Distortion |
| `04-swiss-editorial` | Swiss Editorial |
| `05-cyanotype-blueprint` | Cyanotype Blueprint |
| `06-risograph-print` | Risograph Print |
| `07-topographic-lines` | Topographic Lines |
| `08-paper-cut-relief` | Paper Cut Relief |
| `09-naturalist-specimen` | Naturalist Specimen |
| `10-technical-line-art` | Technical Line Art |
| `11-ink-wash` | Ink Wash |
| `12-photogravure` | Photogravure |

</details>

Assets: `assets/photo-to-poster/` · [photo-to-poster.md](.agents/skills/yihang-idea-to-visual/references/photo-to-poster.md)  
Scripts: `inspect_photo.py` · `compose_poster.py` · `validate_poster.py` · `export_posters.py`  
Local output: `.idea-to-visual/photo-to-poster-output/` (not committed)

This repository **does not bundle a cloud image API**. Art panels are generated only when the host exposes a real image tool. Otherwise the limit is disclosed. Carousel typesetting can still continue on local plates.

---

## 09 — INSTALLATION

Use the [Vercel Skills CLI](https://github.com/vercel-labs/skills). Do not manually download or copy `SKILL.md`.

### Requirements

- Node.js **22.20** or later  
- npm / npx  
- Cursor  
- For layout and QA: Python **3.10+**, Pillow **10+**

```bash
node -v
npm -v
python -m pip install "Pillow>=10"
```

### Cursor project install (recommended)

```bash
npx skills add dxl11/yihang-idea-to-visual --skill yihang-idea-to-visual -a cursor
```

### Cursor global install

```bash
npx skills add dxl11/yihang-idea-to-visual --skill yihang-idea-to-visual -a cursor -g
```

### Other install commands

```bash
npx skills add dxl11/yihang-idea-to-visual --list
npx skills add dxl11/yihang-idea-to-visual --skill yihang-idea-to-visual -a cursor -y
npx skills add . --list
npx skills list
npx skills ls -a cursor
```

| Scope | Flag | Typical path |
|---|---|---|
| Project | omit `-g` | `.agents/skills/yihang-idea-to-visual/` |
| Global | `-g` | `~/.cursor/skills/yihang-idea-to-visual/` |

A successful install includes `references/`, `scripts/`, `schemas/`, and `assets/`. Do not also copy into `.cursor/skills/`.

### Verify installation

1. Confirm `SKILL.md` exists.  
2. Frontmatter `name` is `yihang-idea-to-visual`.  
3. `references/`, `scripts/`, `schemas/`, and `assets/` are present.  
4. In Cursor, run `/yihang-idea-to-visual`.

### Update and uninstall

```bash
npx skills check
npx skills update yihang-idea-to-visual
npx skills update yihang-idea-to-visual -g
npx skills remove yihang-idea-to-visual -a cursor
npx skills remove yihang-idea-to-visual -a cursor -g
```

If the CLI changes, defer to [commands.md](https://github.com/vercel-labs/skills/blob/main/docs/commands.md).

---

## 10 — HOW TO USE

1. Open the project in Cursor.  
2. Invoke `/yihang-idea-to-visual`, or describe the creative request.  
3. Default start is Thought Reviewer; you may skip it. Then confirm each stage.

```text
User: Use Yihang Idea to Visual to turn these notes into a Xiaohongshu carousel.
AI: Enter STEP 00 Thought Reviewer, restate the claim, and ask one key question…
User: Skip review and polish directly.
AI: Enter STEP 01, polish the article → lock → ask whether to continue to titles…
```

Platform profiles: [profiles.json](.agents/skills/yihang-idea-to-visual/assets/platform-profiles/profiles.json)

<details>
<summary>Helper scripts</summary>

```bash
python .agents/skills/yihang-idea-to-visual/scripts/build_thought_index.py --help
python .agents/skills/yihang-idea-to-visual/scripts/build_reference_index.py --help
python .agents/skills/yihang-idea-to-visual/scripts/retrieve_cover_references.py --help
python .agents/skills/yihang-idea-to-visual/scripts/prepare_photo_background.py --help
python .agents/skills/yihang-idea-to-visual/scripts/render_pages.py --list-templates
python .agents/skills/yihang-idea-to-visual/scripts/validate_project.py --help
python .agents/skills/yihang-idea-to-visual/scripts/package_export.py --help
python .agents/skills/yihang-idea-to-visual/scripts/project_state_machine.py --help
```

</details>

Keep private project data under `.idea-to-visual/projects/` (gitignored).

---

## 11 — PROJECT STRUCTURE

```text
yihang-idea-to-visual/
├── README.md / README.en.md
├── docs/assets/
│   ├── readme-banner.svg
│   ├── darkroom-workflow.svg
│   ├── capability-strip.svg
│   └── showcase/
├── LICENSE / ASSET-LICENSES.md / CONTRIBUTING.md / CHANGELOG.md
├── pyproject.toml / .gitignore
├── .github/workflows/validate.yml
├── .agents/skills/yihang-idea-to-visual/
│   ├── SKILL.md
│   ├── references/
│   ├── scripts/
│   ├── schemas/
│   └── assets/
│       ├── thought-library/
│       ├── visual-reference-library/
│       └── photo-to-poster/
├── examples/
└── tests/
```

---

## 12 — DOCUMENTATION

| Document | Contents |
|---|---|
| [SKILL.md](.agents/skills/yihang-idea-to-visual/SKILL.md) | Skill workflow |
| [thought-reviewer.md](.agents/skills/yihang-idea-to-visual/references/thought-reviewer.md) | Thought review |
| [photo-to-poster.md](.agents/skills/yihang-idea-to-visual/references/photo-to-poster.md) | Photo posters |
| [photo-background.md](.agents/skills/yihang-idea-to-visual/references/photo-background.md) | Cover/body plates |
| [state-machine.md](.agents/skills/yihang-idea-to-visual/references/state-machine.md) | Resume and locks |
| [quality-and-export.md](.agents/skills/yihang-idea-to-visual/references/quality-and-export.md) | QA and ZIP |
| [CHANGELOG.md](CHANGELOG.md) | Version history |
| [ASSET-LICENSES.md](ASSET-LICENSES.md) | Asset licenses |

---

## 13 — PRIVACY & LICENSE

- Code and docs: MIT ([LICENSE](LICENSE))  
- Images / fonts / logos: [ASSET-LICENSES.md](ASSET-LICENSES.md)  
- Banner, workflow diagram, and DEMO showcase pages are original project assets (MIT)  
- Do not commit private articles, private references, private thought notes, private brand kits, API keys, or tokens  
- Do not bundle unauthorized third-party fonts, images, or copyrighted full books  
- Unknown-license references: internal analysis only  
- Thought-library citations must be traceable  

### Current limitations

- No bundled cloud image API  
- Platform sizes are configurable defaults — verify against official sources when needed  
- Semantic reference analysis depends on host vision  
- CJK rendering depends on local fonts  
- Thought Reviewer depends on the host agent’s reasoning and optional search; the library does not ingest entire bookshelves  
- The visual reference library currently has `total_assets: 0`

---

## 14 — FAQ

**Q: `npx skills` complains about Node version?**  
Upgrade to Node.js 22.20+.

**Q: Cursor does not show the skill?**  
Confirm `-a cursor` and reload Cursor. Project path should be `.agents/skills/yihang-idea-to-visual/SKILL.md`.

**Q: Do I need to copy files by hand?**  
No. Always use `npx skills add ...`.

**Q: Will I get duplicate skill copies?**  
Project installs use `.agents/skills/`. Do not also copy into `.cursor/skills/`.

**Q: Garbled Chinese in rendered PNGs?**  
Point `cjk_font_path` at an installed, licensed font. Missing fonts fail loudly.

**Q: Can I still make carousels without an image tool?**  
Yes. Cover, body, QA, and ZIP continue with local typesetting. Prompt-generation steps disclose the limit.

---

## 15 — CONTRIBUTING

See [CONTRIBUTING.md](CONTRIBUTING.md). Before opening a PR:

```bash
python -m pytest
```

Keep the skill id `yihang-idea-to-visual`, never commit private user content, and keep the Chinese and English READMEs aligned.

---

<p align="center">
  <a href="https://github.com/dxl11/yihang-idea-to-visual">github.com/dxl11/yihang-idea-to-visual</a>
</p>
