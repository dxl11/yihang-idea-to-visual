<p align="center">
  <img src="docs/assets/readme-banner.svg" alt="Idea to Visual — 让想法在暗房中显影" width="100%" />
</p>

<p align="center">
  <a href="README.en.md">English</a>
  · 简体中文 ·
  <a href="https://github.com/dxl11/yihang-idea-to-visual">GitHub</a>
  ·
  <a href="https://agentskills.io/specification">Agent Skills</a>
</p>

<p align="center">
  Agent Skill · Cursor · Python 3.10+ · Pillow 10+
</p>

---

## 01 — HERO

**Yihang Idea to Visual** 是一款符合 Agent Skills 标准的 AI 内容创作 Skill。它把原始想法经过思想审阅、文章润色、标题创作、封面设计、图文排版和质量审核，最终变成可以发布的图片和 ZIP。

品牌叙事：**暗房中，想法显影为可发布图文。**  
工位顺序：`EXPOSE → DEVELOP → FIX → WASH → DRY`。

这是**单一 Skill**（`yihang-idea-to-visual`），不是 Agent、不是多 Agent 团队、不是 MCP Server，也不是 Web 应用。Thought Reviewer 是内部模块。

**现在安装（Cursor 项目级）**

```bash
npx skills add dxl11/yihang-idea-to-visual --skill yihang-idea-to-visual -a cursor
```

Node.js **22.20+** · 不要手动复制 `SKILL.md`  
全局安装加 `-g`。非交互安装加 `-y`。完整说明见 [09 — INSTALLATION](#09--installation)。

仓库入口：`.agents/skills/yihang-idea-to-visual/SKILL.md`

---

## 02 — THE IDEA

个人图文生产经常断在半路：观点还没想清楚，文章已被改写；标题、封面、分页和导出彼此脱节。

Idea to Visual 把这条链路收成一次暗房流程。你负责思考与表达；Skill 负责审阅、编辑、设计、排版与打包。

<table>
  <tr>
    <td width="20%"><strong>THINK</strong><br/>理解思想，审阅观点。</td>
    <td width="20%"><strong>WRITE</strong><br/>保留作者立场，优化表达。</td>
    <td width="20%"><strong>ART DIRECT</strong><br/>从视觉概念到封面设计。</td>
    <td width="20%"><strong>COMPOSE</strong><br/>语义分页，精确中文排版。</td>
    <td width="20%"><strong>EXPORT</strong><br/>自动校验、版本管理和 ZIP 交付。</td>
  </tr>
</table>

<p align="center">
  <img src="docs/assets/capability-strip.svg" alt="THINK WRITE ART DIRECT COMPOSE EXPORT" width="100%" />
</p>

面向需要持续输出个人 IP 图文的创作者、研究者与经营者。每次创作只选一个发布平台、同一画布尺寸。

---

## 03 — THE DARKROOM

<p align="center">
  <img src="docs/assets/darkroom-workflow.svg" alt="EXPOSE DEVELOP FIX WASH DRY" width="100%" />
</p>

| 工位 | 阶段 | 交付 |
|---|---|---|
| **01 EXPOSE** | Thought Reviewer | 观点被理解、审阅、可跳过 |
| **02 DEVELOP** | 文章润色 | 立场保留，表达变清楚 |
| **03 FIX** | 文章锁定 | 原文完整性保护，禁止擅自删改 |
| **04 WASH** | 标题 · 封面 · 图文 | 单一平台、同一画布尺寸 |
| **05 DRY** | 审核 · 交付 | `00-cover.png` … + `final-export.zip` |

---

## 04 — THE WORKS

以下页面全部由本仓库渲染引擎生成，并明确标记为 **DEMO**。示例文章不是真实用户稿件。Photo-to-Poster 示例使用本地 Pillow 艺术底板完成 `compose_poster.py` 合成；它展示合成能力，不声称宿主图像模型已经出图。

<table>
  <tr>
    <td width="50%">
      <img src="docs/assets/showcase/01-cover.png" alt="DEMO cover design" width="100%" /><br/>
      <strong>01 COVER DESIGN</strong><br/>封面设计 · <code>render_pages.py</code>
    </td>
    <td width="50%">
      <img src="docs/assets/showcase/02-cover-alt.png" alt="DEMO alternate cover" width="100%" /><br/>
      <strong>01 COVER DESIGN</strong><br/>第二套封面结构 · <code>render_pages.py</code>
    </td>
  </tr>
  <tr>
    <td>
      <img src="docs/assets/showcase/03-editorial-01.png" alt="DEMO editorial page 1" width="100%" /><br/>
      <strong>02 EDITORIAL DESIGN</strong><br/>正文分页与中文排版
    </td>
    <td>
      <img src="docs/assets/showcase/04-editorial-02.png" alt="DEMO editorial page 2" width="100%" /><br/>
      <strong>02 EDITORIAL DESIGN</strong><br/>锁定后只做排版、不加删正文
    </td>
  </tr>
  <tr>
    <td>
      <img src="docs/assets/showcase/06-photo-poster.png" alt="DEMO photo to poster" width="100%" /><br/>
      <strong>03 PHOTO TO POSTER</strong><br/>上半区原图像素 + 下半区艺术底板 · <code>compose_poster.py</code>
    </td>
    <td>
      <img src="docs/assets/showcase/05-visual-component.png" alt="DEMO visual components" width="100%" /><br/>
      <strong>04 VISUAL COMPONENTS</strong><br/>信息图与结构化视觉 · <code>render_pages.py</code>
    </td>
  </tr>
</table>

重建这些 DEMO：

```bash
python docs/assets/showcase/build_showcase.py
```

---

## 05 — THE WORKFLOW

七阶段门禁。未确认不得跳过；Thought Reviewer 在用户明确要求时可跳过。新对话读取项目 `state.json` 续作。状态只通过 `scripts/project_state_machine.py` 变更。

0. **STEP 00 Thought Reviewer** — 理解观点、多视角审阅、可选多轮对话。  
1. **STEP 01 思想整理与文章润色** — 保留立场与表达习惯，确认后锁定。  
2. **STEP 02 标题创作** — 基于锁定文章给出 5 个差异化方向。  
3. **STEP 03 封面设计** — 选定平台；最多 3 个视觉问题；先检索并真实加载视觉库；空库须明示；再出三个结构不同的封面；中文标题由 `render_pages.py` 合成。  
4. **STEP 04 图文设计** — 语义分页；三套正文风格预览；文字放不下就加页，不删文。  
5. **STEP 05 整体审核与局部修改** — 缩略图总览；改文必须回到文章阶段。  
6. **STEP 06 质量检查与最终交付** — 输出 `00-cover.png`、`01-page.png`… 与 `final-export.zip`。

背景板政策：用户上传照片时，封面和正文共用该照片，并提供原图底板与处理图底板。未上传则只做默认处理底板。宿主有出图能力就走 Prompt 处理；没有或失败时，说明限制，改用本地底板，继续排版、质检与 ZIP。不得把本地底板说成 Prompt 处理结果。

---

## 06 — THOUGHT REVIEWER

> **EXPOSE** — 润色之前，先让观点在安全灯下显影。

许多想法在润色前尚未想清楚。Thought Reviewer 先理解真实观点，再从多视角审阅。

### 六种审阅视角

1. 哲学思考  
2. 逻辑分析  
3. 批判性思考  
4. 领域专家（按主题动态选择，不固定全开）  
5. 创新思考  
6. 普通读者  

### 八维审阅标准

观点清晰度、思想深度、逻辑严谨性、论据充分性、独特性、反方考验、现实价值、表达潜力。  
定性标签：表现较强 / 值得加强 / 存在关键问题 / 值得深入探索 / 目前未发现突出问题。不做虚假精确打分。

### 思想对话机制

- 每次优先提出**一个**关键问题并等待作者判断  
- 根据新回答更新审阅  
- 允许作者坚持原观点  
- 作者可随时结束审阅，或明确要求进入文章润色  

### 三种审阅模式

| 模式 | 说明 |
|---|---|
| 标准模式（默认） | 先肯定有价值观察，再指出问题与方向 |
| 深度批判模式 | 用户主动要求时，优先检验论证、证据、假设与反方 |
| 轻量模式 | 只保留核心观点、一个亮点、一个问题 |

### 思想知识库

目录：`.agents/skills/yihang-idea-to-visual/assets/thought-library/`

- 精选方法卡片  
- 索引：`scripts/build_thought_index.py` → `catalog.json`  
- 私有专家资料放入 `private/`（gitignore）  
- 引用须区分原文与 AI 解释，记录作者 / 书名 / 章节 / 页码；不得伪造出处  
- 不要把受版权保护的完整书籍提交到公开仓库  

详见 [thought-library/README.md](.agents/skills/yihang-idea-to-visual/assets/thought-library/README.md) 与 [thought-reviewer.md](.agents/skills/yihang-idea-to-visual/references/thought-reviewer.md)。

---

## 07 — VISUAL SYSTEM

### 视觉参考库

目录：`.agents/skills/yihang-idea-to-visual/assets/visual-reference-library/`

当前**尚未收录图片**，只有分类目录与空 `catalog.json`（`total_assets: 0`）。

- 封面 STEP 03 必须运行 `retrieve_cover_references.py`。  
- 空库 → 明示无图参考，仅用品牌规范与封面规则继续。  
- 有匹配 → 将已验证绝对路径传入宿主图像工具原生参考输入。路径写进 Prompt ≠ 已加载。  
- 不得假装存在尚未上传的参考图。

以后添加素材：把图片放入分类目录，记录来源 / 作者 / 授权，运行 `build_reference_index.py --full`。私有或未知授权图片放入 `private/`。

脚本：`build_reference_index.py` · `retrieve_cover_references.py` · `create_contact_sheet.py`

### 三层品牌系统

1. **长期品牌身份**  
2. **个人视觉偏好** — 更新须用户明确同意  
3. **当前项目风格**  

样本：[brand-profile.sample.json](.agents/skills/yihang-idea-to-visual/assets/brand-kit/brand-profile.sample.json)  
真实 Logo / 偏好放入 `assets/brand-kit/private/`。无品牌名时使用中性设计。

---

## 08 — PHOTO TO POSTER

上传一张或多张照片，按 12 种 Recipe 逐张生成独立竖版海报。默认 **1080×1440 / 3:4**。

硬规则：一张照片一张海报；禁止拼贴 / 九宫格 / 多图合并；上半区用原图像素；下半区才是艺术生成；多张照片即使同风格也要分别调用生成任务。

流程：分析照片 → 推荐 3 个风格 → 用户选择 → 逐张生成与合成 → 单张重生不影响其他 → ZIP。

<details>
<summary>12 种 Recipe</summary>

| ID | 名称 |
|---|---|
| `01-minimal-abstract` | 极简几何抽象 |
| `02-linocut-travel` | 油毡版画旅行手记 |
| `03-raster-distortion` | 光栅线场实验 |
| `04-swiss-editorial` | 瑞士国际主义编辑 |
| `05-cyanotype-blueprint` | 蓝晒艺术蓝图 |
| `06-risograph-print` | 复古孔版印刷 |
| `07-topographic-lines` | 地形等高线 |
| `08-paper-cut-relief` | 纸雕浮雕 |
| `09-naturalist-specimen` | 自然博物志 |
| `10-technical-line-art` | 技术线描 |
| `11-ink-wash` | 东方水墨 |
| `12-photogravure` | 复古铜版摄影 |

</details>

资源：`assets/photo-to-poster/` · [photo-to-poster.md](.agents/skills/yihang-idea-to-visual/references/photo-to-poster.md)  
脚本：`inspect_photo.py` · `compose_poster.py` · `validate_poster.py` · `export_posters.py`  
本地输出：`.idea-to-visual/photo-to-poster-output/`（不提交）

本仓库**不内置云端图像生成 API**。宿主有出图工具时才生成艺术底板；没有则说明限制，不得虚构接口。轮播排版仍可用本地底板继续。

---

## 09 — INSTALLATION

使用 [Vercel Skills CLI](https://github.com/vercel-labs/skills)。不要手动下载或复制 `SKILL.md`。

### 环境要求

- Node.js **22.20** 或更高  
- npm / npx  
- Cursor  
- 排版与校验建议：Python **3.10+**、Pillow **10+**

```bash
node -v
npm -v
python -m pip install "Pillow>=10"
```

### Cursor 项目级安装（推荐）

```bash
npx skills add dxl11/yihang-idea-to-visual --skill yihang-idea-to-visual -a cursor
```

### Cursor 全局安装

```bash
npx skills add dxl11/yihang-idea-to-visual --skill yihang-idea-to-visual -a cursor -g
```

### 其他安装命令

```bash
npx skills add dxl11/yihang-idea-to-visual --list
npx skills add dxl11/yihang-idea-to-visual --skill yihang-idea-to-visual -a cursor -y
npx skills add . --list
npx skills list
npx skills ls -a cursor
```

| 范围 | 命令 | 典型路径 |
|---|---|---|
| 项目级 | 不加 `-g` | `.agents/skills/yihang-idea-to-visual/` |
| 全局 | 加 `-g` | `~/.cursor/skills/yihang-idea-to-visual/` |

安装后包含 `references/`、`scripts/`、`schemas/`、`assets/`。不要再复制到 `.cursor/skills/`。

### 验证安装

1. 确认 `SKILL.md` 存在。  
2. Frontmatter `name` 为 `yihang-idea-to-visual`。  
3. `references/`、`scripts/`、`schemas/`、`assets/` 齐全。  
4. 在 Cursor 中输入 `/yihang-idea-to-visual`。

### 更新与卸载

```bash
npx skills check
npx skills update yihang-idea-to-visual
npx skills update yihang-idea-to-visual -g
npx skills remove yihang-idea-to-visual -a cursor
npx skills remove yihang-idea-to-visual -a cursor -g
```

若 CLI 参数变更，以 [commands.md](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) 为准。

---

## 10 — HOW TO USE

1. 用 Cursor 打开已安装该 Skill 的项目。  
2. 调用 `/yihang-idea-to-visual`，或直接描述创作需求。  
3. 默认先进入 Thought Reviewer；可要求跳过。之后按阶段确认。

```text
用户：帮我用 Yihang Idea to Visual，把这段笔记做成小红书图文。
AI：进入 STEP 00 Thought Reviewer，先提炼观点并提出一个关键问题……
用户：先跳过审阅，直接润色。
AI：进入 STEP 01，整理文章 → 确认锁定 → 询问是否进入标题创作……
```

平台配置：[profiles.json](.agents/skills/yihang-idea-to-visual/assets/platform-profiles/profiles.json)

<details>
<summary>常用脚本</summary>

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

私人项目数据放在 `.idea-to-visual/projects/`（gitignore）。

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

| 文档 | 内容 |
|---|---|
| [SKILL.md](.agents/skills/yihang-idea-to-visual/SKILL.md) | Skill 主流程 |
| [thought-reviewer.md](.agents/skills/yihang-idea-to-visual/references/thought-reviewer.md) | 思想审阅 |
| [photo-to-poster.md](.agents/skills/yihang-idea-to-visual/references/photo-to-poster.md) | 照片海报 |
| [photo-background.md](.agents/skills/yihang-idea-to-visual/references/photo-background.md) | 封面/正文背景板 |
| [state-machine.md](.agents/skills/yihang-idea-to-visual/references/state-machine.md) | 状态恢复 |
| [quality-and-export.md](.agents/skills/yihang-idea-to-visual/references/quality-and-export.md) | 质检与 ZIP |
| [CHANGELOG.md](CHANGELOG.md) | 版本记录 |
| [ASSET-LICENSES.md](ASSET-LICENSES.md) | 素材授权 |

---

## 13 — PRIVACY & LICENSE

- 代码与文档：MIT（[LICENSE](LICENSE)）  
- 图片 / 字体 / Logo：见 [ASSET-LICENSES.md](ASSET-LICENSES.md)  
- Banner、工作流图与 DEMO 展示页为本项目原创资产，MIT  
- 不提交私人文章、私有参考图、私有思想笔记、私有品牌包、API Key / Token  
- 不打包未授权第三方字体、图片或完整受版权保护书籍  
- 未知授权参考图仅可内部分析  
- 思想知识库引用必须可追溯  

### 当前版本限制

- 不内置云端图像生成 API  
- 平台尺寸为可配置默认值，需按需核验官方来源  
- 参考库视觉语义分析依赖宿主读图能力  
- 中文渲染依赖本机字体  
- Thought Reviewer 依赖宿主推理与可选检索；知识库不会自动读完整书架  
- 视觉参考库当前 `total_assets: 0`

---

## 14 — FAQ

**Q: `npx skills` 报 Node 版本过低？**  
升级到 Node.js 22.20+。

**Q: Cursor 里找不到 Skill？**  
确认 `-a cursor`，并重启 Cursor。项目级路径应为 `.agents/skills/yihang-idea-to-visual/SKILL.md`。

**Q: 需要手动复制文件吗？**  
不需要。一律使用 `npx skills add ...`。

**Q: 会不会装出两套重复 Skill？**  
项目级安装到 `.agents/skills/`。请勿再手工复制到 `.cursor/skills/`。

**Q: 排版脚本乱码？**  
配置本机已授权中文字体。缺失字体会明确报错。

**Q: 没有图像生成工具还能做图文吗？**  
能。封面、正文、质检和 ZIP 继续走本地排版。需要 Prompt 出图的步骤会明示限制。

---

## 15 — CONTRIBUTING

见 [CONTRIBUTING.md](CONTRIBUTING.md)。提交前运行：

```bash
python -m pytest
```

请保持 Skill 名称为 `yihang-idea-to-visual`，不要提交私人内容，并保持中英文 README 同步。

---

<p align="center">
  <a href="https://github.com/dxl11/yihang-idea-to-visual">github.com/dxl11/yihang-idea-to-visual</a>
</p>
