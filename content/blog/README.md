# Ezdan website blog – how to add a post

Every blog post is ONE JSON file in this folder: `content/blog/<slug>.json`.
Run `python3 tools/build.py`, commit and push to `main` – the post appears at
`/blog/<slug>/` (English), `/ml/blog/<slug>/` and `/hi/blog/<slug>/`, on the blog
list, in "Latest from our blog" on the home page, in the RSS feeds
(`/blog/feed.xml`, `/ml/blog/feed.xml`, `/hi/blog/feed.xml`), in the sitemap, and as a
"guide" link on every course page listed in `courses`.

Copy `_template.json.txt` to `<slug>.json` and fill it in.

| Field | Meaning |
|---|---|
| `slug` | URL part, lowercase-with-hyphens, starts with the main keyword (e.g. `fire-and-safety-course-vs-hse-diploma`). Never change it after publishing. |
| `date` | Publication date, `YYYY-MM-DD`. Posts are listed newest first. |
| `updated` | Optional: date of a meaningful update. |
| `category` | One of `careers`, `safety`, `engg`, `mgmt`, `intl`. |
| `courses` | Course slugs this post is about (see `tools/data.py`), e.g. `["diploma-in-fire-and-safety"]`. |
| `title` | `{"en": ..., "ml": ..., "hi": ...}` – keyword first, ideally ≤ 60 characters in English. |
| `desc` | Search description per language, 120–155 characters, mention Kollam/Kerala where natural. |
| `body` | HTML per language: `<p>`, `<h2>`, `<h3>`, `<ul>`, `<ol>`, `<table>`, `<a>`, `<b>`. No `<h1>` (the title is the H1). Link to course pages with `../../courses/<slug>/`. |
| `faq` | Per language, a list of `[question, answer]` pairs (2–4). Use `[]` for none. |
| `draft` | Optional `true` = not published. |

Rules (same as all Ezdan content): original writing; facts only from Ezdan's course data or
the awarding bodies, checked on the day; no fees, durations, batch dates, accreditation or
approved-centre claims unless the office confirmed them; never promise a job, salary or visa
("placement assistance" only); never mention HSE Master. Technical names stay in English in
the Malayalam and Hindi versions.

After publishing: submit the new URLs (all three languages) with IndexNow (see
`claude/ezdan-new-website.md` in the project) and request Google indexing for the English URL.
