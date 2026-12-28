# Cover / body background plates

Not Photo-to-Poster. Applies to **cover and all body pages**.

Assets: [assets/templates/photo-background-prompts/](../assets/templates/photo-background-prompts/)

## Policy

| User photo? | Cover | Body pages | Variants |
|---|---|---|---|
| Uploaded | Use that photo as the plate | Same policy | **original** + **processed** (both required) |
| None | Default generated plate | Same policy | **processed only** — no fake “original” |

Cover and content share this policy. Do not give the cover a user photo and give body pages a blank default (or the reverse).

## Image-tool capability

Prompt processing is kept. Use it only when the host exposes a real image tool.

| Host image tool | Behavior |
|---|---|
| Available | Attempt recipe processing with native `reference_image_paths`. Fit original locally. Typeset after the chosen plate exists. |
| Missing / generation failed | Disclose the limit. Do **not** fake a processed image. Write local plates with `prepare_photo_background.py` and **continue** cover, body, QA, and export. |

Local plates are Pillow outputs: original fit (no stretch), optional local wash, or a programmatic default. They are never labeled as prompt-processed.

## Uploaded photo

```text
原图 ──► 变体 original：适配 3:4（不拉伸）当背景板 → render_pages 叠字
     └──► 变体 processed：
            有出图能力 → 宿主图像工具 + reference_image_paths + Recipe → 背景板 → 叠字
            无出图能力 / 生成失败 → 本地 fallback 底板 → 说明限制 → 继续排版与导出
```

Show both variants when prompt processing succeeded (cover + a representative body page). If processing was skipped, show the original plate and disclose that the processed variant is a local fallback.

Original plate: fit/crop without stretching the subject. Still typeset with Pillow — the image model does not paint Chinese.

Processed plate: native image reference required. Path-in-prompt ≠ loaded.

Judge the recipe from the photo’s subject and mood before processing. Default with a lifestyle / cafe / still-life photo: `01-soft-editorial`.

## No upload

Run `04-default-generated` when the host can generate.  
If it cannot, write the local default plate and continue.  
**Do not** invent an original-photo background.

## CLI

```bash
# user uploaded; host may generate
python scripts/prepare_photo_background.py --photo <file> --output-background design/photo-backgrounds/processed.png --job-out design/photo-background-job.json --image-tool available

# user uploaded; no image tool or generation failed
python scripts/prepare_photo_background.py --photo <file> --output-background design/photo-backgrounds/processed.png --job-out design/photo-background-job.json --image-tool unavailable

# no upload
python scripts/prepare_photo_background.py --output-background design/photo-backgrounds/default.png --job-out design/photo-background-job.json --image-tool unavailable
```

`--image-tool failed` is the same continue-with-local-plates path as `unavailable`, after a real generation attempt failed.
