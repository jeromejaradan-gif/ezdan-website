# Ezdan Institute of Technology – website (GitHub Pages)

Static site in English, Malayalam and Hindi. Content lives in `tools/data.py`.

- Build: `python3 tools/build.py` → writes the site into `docs/`
- GitHub Pages: Settings → Pages → Deploy from branch `main`, folder `/docs`
- Custom domain: set `SITE["base"]` in `tools/data.py` to `https://www.<domain>`, add `docs/CNAME` containing `www.<domain>`, rebuild, push.
