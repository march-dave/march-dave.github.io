# Homepage and app catalog

Edit the source files here, then run these commands at the repository root with Python 3.10 or later. No dependencies are required.

```sh
python3 _catalog/build.py
python3 _catalog/verify.py
python3 -m http.server 4180 --bind 127.0.0.1
```

Preview at http://127.0.0.1:4180/ and commit the generated pages and sitemap with source changes. Pages serves the master branch from the root. English uses the root paths. Other locales use a lower-case language code after the site or catalog root, for example /zh-hant/ or /apps/ko/. Leave the independent SumFall game, Google verification file, robots.txt and app-ads.txt in place.

- `languages.json` lists website languages and the native names used in the language menu. English must be first.
- `locales/<code>.json` holds all interface strings, categories, descriptions, instructions and FAQ pairs in one language. The headline and hero allow trusted HTML. Use matching keys in every locale.
- `order.json` sets the app and FAQ order, stable anchors and categories. Keep BLE Finder first. The first four apps appear on the homepage.
- `apps.json` stores Play IDs, screenshot counts, privacy URLs and optional app interface languages. Only set the latter after checking the app resources. Store listing translations and the language of a web page do not establish the languages available in an app.
- Standard app detail pages can include a `review` entry with a `publisher`, a direct English review `url` and a local `badge` filename under `apps/assets/badges/`. Use the light-background artwork and keep email tracking links out of the site. The localized `englishReview` label identifies the publisher and the new tab.
- Put complete translated screenshot sets under `apps/assets/shots/<lower-case-code>/` with the same filenames as the default set. The generator checks for every image in a set before switching the whole gallery.
- For new locales check direction, punctuation, Play language codes and script checks in the generator and verifier. Test the menu and the longest headings on a narrow screen.
- `site-tags.html` holds the Search Console verification tag, which only the home pages carry.
- `analytics.html` holds the Google tag (gtag.js). Every generated page includes it, so catalog and guide visits are measured too. Local previews send page views as well: filter the 127.0.0.1 hostname in reports or block the tag while testing.
- `apps/assets/` holds shared fonts, icons, screenshots, styles and interaction code. Home page overrides live in `css/home.css`.
- Play detail links identify catalog referrals with `utm_source=diamond_dave` and the app slug as campaign. They do not identify the visitor's previous website.

Check language switching, search, screenshots and contact form validation without sending test messages. If retiring an app, handle its old URLs separately. The generator does not delete existing files.
