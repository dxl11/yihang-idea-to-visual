# Project State Machine

`scripts/project_state_machine.py` is the only writer for stage status, article lock metadata, and operation logs. Chat can collect confirmation; it must not hand-edit `state.json` to skip stages.

## Commands

```bash
python scripts/project_state_machine.py --project <dir> get
python scripts/project_state_machine.py --project <dir> init
python scripts/project_state_machine.py --project <dir> transition --to thought_ready --confirm
python scripts/project_state_machine.py --project <dir> transition --to article_review --skip-thought
python scripts/project_state_machine.py --project <dir> lock-article --article content/article-draft.md --confirm
python scripts/project_state_machine.py --project <dir> lock-stage --stage title --confirm
python scripts/project_state_machine.py --project <dir> unlock-stage --stage title --confirm --reason "user asked to change title"
python scripts/project_state_machine.py --project <dir> revise-article --confirm --reason "user asked to change locked text"
python scripts/project_state_machine.py --project <dir> recover
```

## Legal advances

Keep the 15 statuses from the schema. Typical path:

`thought_review` → `thought_ready` → `article_review` → `article_locked` → `title_review` → `title_locked` → `platform_selected` → `cover_preview` → `cover_locked` → `editorial_preview` → `editorial_locked` → `pages_generated` → `review` → `finalized` → `exported`

Also allowed:

- Thought Reviewer skip: `thought_review` → `article_review` only with `--skip-thought`.
- After title lock, platform may be recorded as `platform_selected`, or the project may move `title_locked` → `cover_preview` when the user already confirmed platform and canvas.
- After export, revisions may return `exported` → `review`.

Illegal examples: `article_locked` → `cover_preview`, `title_review` → `cover_preview`. Reaching `article_locked` requires `lock-article`.

Most forward advances require `--confirm`. Same-status calls are idempotent no-ops.

## Article lock

On lock the machine writes:

- `content/final-article.md`
- `history/articles/article_vNNN.md`
- `article_version`, `article_sha256`, `article_locked_at`, `article_metadata`
- a `history/versions.json` entry

Locked text cannot be overwritten in place. To change it, run `revise-article`, then lock again. Old snapshots stay on disk. Title, cover, and editorial locks are cleared; warn the user to reconfirm them.

## Durability

- State and version files use temp-file + replace writes.
- Each project takes `.project.lock` so two processes cannot mutate it at once.
- `history/operations.jsonl` records `operation_id`, `timestamp`, `previous_state`, `new_state`, `operation_type`, `success`, `error_message`.
- `recover` rebuilds a corrupt/missing `state.json` from the last successful log line when possible. If status is ahead of generated PNGs, `resume_from` points at the last safe node; it does not invent images.
- A hash mismatch on a locked article is reported and blocks a clean recovery `ok`.
