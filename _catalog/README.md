# Homepage and app catalog

Edit the source files here, then run these commands at the repository root with Python 3.10 or later. No dependencies are required.

```sh
python3 _catalog/build.py
python3 _catalog/verify.py
python3 -m http.server 4180 --bind 127.0.0.1
```

Preview at http://127.0.0.1:4180/ and commit the generated pages and sitemap with source changes. Pages serves the master branch from the root. English uses the root paths. Other locales use /ko/, /ja/, /es/ and /pt-br/ after the site or catalog root. Leave the independent SumFall game, Google verification file, robots.txt and app-ads.txt in place.

- `apps.json` contains Play IDs, app names, screenshot counts and privacy URLs.
- `copy.tsv` has slug, category, five summaries and five getting-started texts. Row order determines featured apps. BLE Finder is first.
- `faq.tsv` has a stable anchor, five questions and five answers.
- `ui.tsv` contains a key and five values. The translation order in all three files is English, Korean, Japanese, Spanish and Brazilian Portuguese. Separate columns with tabs. Only trusted editors should change UI strings as some contain HTML.
- `site-tags.html` retains existing home page verification and analytics.
- `apps/assets/` holds shared fonts, icons, screenshots, styles and interaction code. Home page overrides live in `css/home.css`.
- Play detail links identify catalog referrals with `utm_source=diamond_dave` and the app slug as campaign. They do not identify the visitor's previous website.

Check language switching, search, screenshots and contact form validation without sending test messages. If retiring an app, handle its old URLs separately. The generator does not delete existing files.
