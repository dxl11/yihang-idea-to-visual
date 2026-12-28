# README 品牌级视觉重构报告

日期：2026-12-28  
范围：`README.md`、`README.en.md`、`docs/assets/`

## 视觉架构

- 方向：Darkroom Editorial + Swiss Grid + Independent Magazine
- 色彩：暖纸白 `#F3EEE6`、墨黑 `#141210`、暗房朱红 `#D6451D`、胶片灰 `#8A847A`
- 叙事工位：EXPOSE → DEVELOP → FIX → WASH → DRY
- GitHub 约束：Markdown、HTML table、details、仓库内 SVG/PNG；无自定义 CSS / JS

## 页面结构

01 HERO → 02 THE IDEA → 03 THE DARKROOM → 04 THE WORKS → 05 THE WORKFLOW → 06 THOUGHT REVIEWER → 07 VISUAL SYSTEM → 08 PHOTO TO POSTER → 09 INSTALLATION → 10 HOW TO USE → 11 PROJECT STRUCTURE → 12 DOCUMENTATION → 13 PRIVACY & LICENSE → 14 FAQ → 15 CONTRIBUTING

中英文结构、安装命令、版本能力边界保持一致。

## 新增资产

| 文件 | 作用 |
|---|---|
| `docs/assets/readme-banner.svg` | 首屏 Banner，1600×700 |
| `docs/assets/darkroom-workflow.svg` | 五工位流程图，1600×600 |
| `docs/assets/capability-strip.svg` | THINK / WRITE / ART DIRECT / COMPOSE / EXPORT |
| `docs/assets/showcase/01-cover.png` | DEMO 封面 |
| `docs/assets/showcase/02-cover-alt.png` | DEMO 第二套封面 |
| `docs/assets/showcase/03-editorial-01.png` | DEMO 正文页 |
| `docs/assets/showcase/04-editorial-02.png` | DEMO 正文页 |
| `docs/assets/showcase/05-visual-component.png` | DEMO 信息图 |
| `docs/assets/showcase/06-photo-poster.png` | DEMO 海报合成 |
| `docs/assets/showcase/build_showcase.py` | 用项目引擎重建 DEMO |

旧文件 `docs/assets/readme-banner.png` 与对应 prompt json 已移除，避免与新 Banner 并存。

## 真实性说明

- 展示页均由 `render_pages.py` 或 `compose_poster.py` 生成，并标记 DEMO。
- Photo-to-Poster 示例使用本地 Pillow 艺术底板，不声称宿主图像模型已出图。
- 视觉参考库仍为空：`total_assets: 0`。
- 仓库仍不内置云端图像生成 API。

## 保留的关键技术信息

- Node.js 22.20+、Python 3.10+、Pillow 10+
- Skills CLI 项目级 / 全局 / 非交互安装与卸载命令
- Thought Reviewer 六视角、八维标准、三种模式
- 七阶段工作流与状态恢复
- Photo-to-Poster 12 Recipe
- 三层品牌系统
- 全部重要脚本入口
- 隐私、版权、当前能力边界、FAQ、贡献指南

## 资源完整性检查

实测结果：

1. README 相对图片与文档路径均指向仓库内现有文件，无缺失。
2. 三份 SVG 均为 UTF-8，中英文案可显示。
3. Showcase PNG 尺寸均为 1080×1440，由项目引擎生成。
4. 中英文 README 均含安装命令与 01–15 章节标记。
5. `python -m pytest` 连续三次通过。
6. Banner、工作流、能力条已在本地浏览器打开核对。GitHub 会按 `width="100%"` 缩放这些图片。

## 验收对照

| 项 | 结果 |
|---|---|
| 首屏品牌识别 | Banner 使用 IDEA TO VISUAL 与暗房朱红 |
| 工作室气质 | 编辑网格、编号、留白，避免 SaaS 卡片风 |
| 作品展示 | 6 张真实引擎 DEMO |
| 暗房五阶段 | 独立 SVG 信息图 |
| 技术信息完整 | 见上文清单 |
| 中英一致 | 同一结构与同一资产 |
| 移动端 | 图片 `width="100%"`，宽表改为顺序阅读 |
