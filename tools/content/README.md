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
