# Content Editing — STEP 01

## Goal

Transform raw user input into a clear, publishable article while preserving the author's voice and intent.

Thought Reviewer (STEP 00) runs **before** this stage unless the user explicitly skips it. Prefer `thought/deepened-idea.md` when present; otherwise start from `source/original-idea.md`.

## Input types

- Quick notes or sticky thoughts
- Unstructured long drafts
- Scattered opinions
- Work notes / meeting remnants
- Speech-to-text transcripts
- Multi-fragment thinking not yet coherent
- Deepened ideas after Thought Reviewer dialogue

## Process

1. **Understand intent** — What does the author actually want readers to take away? Reuse STEP 00 understanding; do not restart critique unless the user asks.
2. **Identify theme** — One primary theme; secondary themes stay supporting.
3. **Map logic** — Cause→effect, problem→insight→action, narrative arc, or claim→evidence.
4. **Restructure** — Headings/sections only when they help reading; do not force a blog template.
5. **Polish language** — Clarity, rhythm, readability; keep characteristic phrasing.
6. **Iterate** — Always edit from the **current draft**, not from the original each time.

## Allowed edits

- Reordering for clearer logic
- Tightening redundant sentences
- Fixing grammar and punctuation
- Clarifying ambiguous pronouns or references
- Splitting oversized paragraphs

## Forbidden edits

- Inventing personal stories the author never told
- Adding statistics or citations without a user-provided source
- Reversing or softening the author's stance for virality
- Inserting trending buzzwords that change meaning
- Claiming expertise the author did not express

## Versioning

On each meaningful revision:

1. Save previous draft under `history/` (or append to `versions.json`).
2. Update `content/article-draft.md`.
3. Do **not** overwrite all history files.

When the user confirms satisfaction:

1. Lock with `scripts/project_state_machine.py lock-article --confirm`. The script writes `content/final-article.md`, SHA-256, version snapshot, and status `article_locked`.
2. Ask whether to enter title creation. **Do not auto-advance.**

## Unlocking later

If the user later changes locked article text:

1. Run `revise-article --confirm --reason "..."`.
2. Explicitly warn that title, cover, and editorial pages may need re-confirmation.
3. After the new draft is confirmed, lock again to create `article_v00N+1`. Old snapshots stay in `history/articles/`.
