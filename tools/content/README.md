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

# Upgrading an existing article (stuck at positions 5–12)

The biggest traffic lever is moving pages that already rank 5–12 into the top 3. Pick them from the
"Articles to upgrade" list of `tools/content/growth_stats.py` (it skips articles with a running title test).
1. Copy `content_seed/articles/NNNN_slug.txt` to `tools/content/raw/` (same file name). Keep the `title:` line and the
   slug as they are: titles are tested by the site itself (`core/ctr_optimizer.py`).
2. Edit it for the searcher, not for length:
   - right after the intro, a 2–3 sentence direct answer to the page's main query (the top query in the data);
   - a summary table near the top if it has none;
   - an FAQ section (`## أسئلة شائعة` / `## FAQ`) answering the page's other top queries, 2–4 sentences each;
   - fix anything wrong or vague, and cut repetition;
   - 2–4 links to closely related pages (articles, `/quran/N/tajweed/`, `/quran/N/tafsir/`, tools) that exist;
   - `meta:` (≤160 chars) answering the main query.
   Existing ayah text may stay as it is; any NEW ayah only as `{{a:S:A}}`.
3. `python3 tools/content/build.py 'tools/content/raw/NNNN*'` → `OK` (it prints the word count before/after; it
   refuses typed ayah text and does not overwrite the live file while there is a problem).
4. Add a link to the upgraded article from 1–2 related articles, then one new blog migration:
   `apply_merges(apps, [], refresh=[upgraded and linking slugs])` (content, excerpt and meta change; title, URL and
   publish date stay).

