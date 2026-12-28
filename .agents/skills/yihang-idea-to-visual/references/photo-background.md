# Cover / body background plates

Not Photo-to-Poster. Applies to **cover and all body pages**.

Assets: [assets/templates/photo-background-prompts/](../assets/templates/photo-background-prompts/)

## Policy

| User photo? | Cover | Body pages | Variants |
|---|---|---|---|
| Uploaded | Use that photo as the plate | Same policy | **original** + **processed** (both required) |
| None | Default generated plate | Same policy | **processed only** — no fake “original” |

Cover and content share this policy. Do not give the cover a user photo and give body pages a blank default (or the reverse).

## Uploaded photo

```text
原图 ──► 变体 original：适配 3:4（不拉伸）当背景板 → render_pages 叠字
     └──► 变体 processed：宿主图像工具 + reference_image_paths + Recipe → 背景板 → 叠字
```

Show both variants (cover + a representative body page). User may pick original, processed, or mix only if they explicitly ask.

Original plate: fit/crop without stretching the subject. Still typeset with Pillow — the image model does not paint Chinese.

Processed plate: native image reference required. Path-in-prompt ≠ loaded.

## No upload

Run `04-default-generated` (no reference photo).  
**Do not** invent an original-photo background.

## CLI

```bash
# user uploaded
python scripts/prepare_photo_background.py --photo <file> --output-background design/photo-backgrounds/processed.png --job-out design/photo-background-job.json

# no upload
python scripts/prepare_photo_background.py --output-background design/photo-backgrounds/default.png --job-out design/photo-background-job.json
```
