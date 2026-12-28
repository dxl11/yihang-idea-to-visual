# Base Prompt — 封面与正文共用背景板

轮播封面和内页使用同一套背景板政策。与 Photo-to-Poster **不是**同一条流水线。

## 两条分支

**A. 用户上传了照片**（封面 + 正文都要用这张图当背景板）

必须同时准备两种背景，供预览/选择（默认两套都出，不要只出一套）：

1. **原图背景** — 用上传照片作为背景板（适配 3:4，不拉伸主体），再由 `render_pages.py` 叠字。
2. **处理图背景** — 把同一张原图作为图像参考，按本目录 Recipe 生成氛围背景，再叠字。

**B. 用户没有上传照片**

只生成 **默认处理背景**（`04-default-generated`）。  
**禁止**虚构一张「原图」或提供原图背景变体。

## 处理图生成指令（仅分支 A 的 processed 变体）

```text
你将收到一张用户上传的原始照片，作为唯一视觉参考。
请把它处理成一张适合图文排版的 3:4 竖版背景图，而不是一张独立海报，也不是原图复制。

目标：
- 保留原场景的主体、空间关系和可识别气质。
- 降低视觉噪音，让画面成为文字背后的氛围层。
- 预留清晰、安静的排字区域（通常在中下部或一侧），该区域内对比要柔和，避免高反差物体切开文字。
- 可做电影感调色、轻微虚化远景、柔化高光、统一色温。
- 允许轻微扩展画布边缘以适配 3:4，但不得拉伸、扭曲主体。
- 不要在生成图里写任何文字、水印、相框、贴纸。
- 不要把多张照片拼进同一张背景。
- 不要做成九宫格或拼贴。

输出：单张完整背景图，供后续用排版脚本叠中文标题和正文。
```

## Production rules

1. Processed-from-user-photo: host tool **must** receive the user photo via `reference_image_paths` (or equivalent).
2. Never overwrite the source photo.
3. Chinese title/body only via `render_pages.py`.
4. Cover and body pages share the same plate policy for this project.
5. No-upload mode: do not invent an original-photo variant.
6. Keep the prompt-processing step. Use it only when the host has a real image tool.
7. If the host cannot generate, or generation fails: disclose, use local plates from `prepare_photo_background.py`, and continue typesetting. Never call a local wash a prompt-processed plate.
