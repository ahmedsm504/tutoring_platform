# Article pipeline

1. Write `tools/content/raw/NNNN_slug.txt` (NNNN = next number after the highest in `content_seed/articles`):
   header lines `title:`, `category:` (tajweed | hifz | kids | quran-life | english), `excerpt:`, `meta:` (≤160 chars),
   `keywords:`, `reading:`, then a line `---`, then markdown. Ayat only as macros `{{a:S:A}}` or `{{a:S:A-B}}`.
2. `python3 tools/content/build.py 'tools/content/raw/NNNN*'` → writes to `content_seed/articles`, checks ≥2000 words,
   meta length, duplicate titles, raw ayah text.
3. Cover: JSON list `[{"slug","cat","glyph","title"}]` → `node tools/content/covers.js covers.json`,
   then `python3 tools/content/thumbs.py <slug>`.
4. New blog migration calling `seed_articles` (and `apply_merges(..., refresh=[...])` for articles whose content changed).
5. Tests: `python3 manage.py test`.

`tools/content/raw/` is a scratch folder and is not committed.

# Expanded question answers (open a question page to Google)

Question pages are `noindex` until the official answer reaches `qna/indexing.MIN_WORDS` (300) words.
1. Write `tools/content/raw/answers/<question-slug>.md` (markdown; full ayat only as `{{a:S:A}}`; tables, examples,
   common mistakes, a short drill, 1–3 links to existing `/blog/<slug>/` articles). Skip slugs in
   `content_seed/question_redirects.json` and `content_seed/question_merges.json` (duplicates merged into another
   question: `{duplicate slug: canonical slug}`; `qna.views.question_redirects()` returns both).
   Before writing, check the question isn't a duplicate of another one (same meaning, different wording or dialect):
   if it is, add it to `question_merges.json` instead (canonical = the one with an expanded answer, else more views).
2. `python3 tools/content/answers.py` → checks length/links/slug and writes `content_seed/answers/<slug>.md`.
3. New qna migration calling `content_seed.seeding.apply_answer_files` (it applies every file; safe to re-run).
