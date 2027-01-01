# Homepage and app catalog

Edit the source files here, then run these commands at the repository root with Python 3.10 or later. No dependencies are required.

```sh
python3 -B _catalog/build.py
python3 -B _catalog/verify.py
python3 -m http.server 4180 --bind 127.0.0.1
```

Preview at http://127.0.0.1:4180/ and commit the generated pages and sitemaps with source changes. Pages serves the master branch from the root. English uses the root paths. Other locales use a lower-case language code after the site or catalog root, for example /zh-hant/ or /apps/ko/. Leave the independent SumFall game, Google verification file, IndexNow key file, robots.txt and app-ads.txt in place.

The full `sitemap.xml` includes every generated page and SumFall. For a separate Search Console comparison, `sitemap-apps.xml` lists only the English detail pages of the first 15 apps in `order.json`. These URLs remain in the full sitemap.

- `languages.json` lists website languages and the native names used in the language menu. English must be first.
- `locales/<code>.json` holds all interface strings, categories, descriptions, instructions and FAQ pairs in one language. The headline and hero allow trusted HTML. Use matching keys in every locale.
- `order.json` sets the app and FAQ order, stable anchors and categories. Keep BLE Finder first. The first four apps appear on the homepage. The English homepage also features Clap Finder. Every app page recommends four other apps: the app that leads its category, then the apps after its own in that category, starting again at the top. `lead` names the leading app of a category; without an entry the first app leads. A category with fewer than five apps is filled up with the first apps of the list, and Magnetometer has a fixed list in `build.py`. `verify.py` checks that each app is linked from at least three other app pages, so moving Magnetometer may need another change.
- `apps.json` stores Play IDs, screenshot counts, privacy URLs and optional app interface languages. Only set the latter after checking the app resources. Store listing translations and the language of a web page do not establish the languages available in an app.
- `tagline` in a locale's app entry says what the app does in the words people search for. The page title is the app name and this text, for example "Magnifier Pro · Magnifying glass app for small print". Keep the whole title near 60 characters, claim nothing the app cannot do and leave out the final full stop. Without a `tagline` the page title uses `summary`. An optional `pageTitle` replaces the whole title. BLE Finder, Magnetometer and Skreela take their titles from their own texts.
- An optional `overview` block in a locale's app entry makes a standard app page longer. It holds numbered `steps` under the heading `use`, features (`points`) under the heading `shows`, and `questions`, each with an optional `link` (`label` and `url`). Add an `intro` too: it becomes the first paragraph and the description in search results. The steps replace the `how` text on the page, and the menu opens the page's own questions. Only the English and Korean Clap Finder pages have this block, and SOLWING 99 needs its own intro checks first. Compare each statement with the screens of the app version on Google Play. The app code can hold values that nobody can choose.
- `search.json` holds words for the app search on the list pages, by language and app: what people type, such as "earbuds" for BLE Finder. Visitors do not see them. Each list also searches the card text, the category and the English title, summary and words. `all` holds words that say nothing about a single app, such as "free" and "download". Give a new app words in every language, only for things it can do. `search.test.cjs` runs everyday searches on the built pages.
- An optional `title` in a locale's app entry supplies the localized Play title for cards, headings and structured data. Keep the original English title in `apps.json` for search. Language names for app interfaces without a matching site locale belong in `APP_LANGUAGE_NAMES` in `build.py`.
- For a locally hosted policy, set `privacy` to the English path and list its translations, including English, in `privacyLanguages`. Edit the HTML fragments in `privacy/<slug>/<code>.html`. The build creates a script-free page under each translated app's `privacy/` path. Other languages link to the English policy. Keep the TunoWave Radio and Spectrum Meter translations aligned with each Android app's data handling and published privacy contact.
- Standard app detail pages can include a `review` entry with a `publisher`, a direct English review `url` and a local `badge` filename under `apps/assets/badges/`. Use the light-background artwork and keep email tracking links out of the site. The localized `englishReview` label identifies the publisher and the new tab.
- Add an entry with an `id`, `label`, `name` and `url` to the locale’s `textLinks` list for BLE Finder or Skreela. These links appear in the dark intro on that language’s app detail page.
- `press.json` lists the articles about an app, one line each, and is the only file to edit for a new article. Give it the language the article is written in (`lang`, a code from `languages.json`), an `id` for the anchor, the `publisher` and the `url`, then build and verify. `press.py` decides where it appears. An English article appears on all 20 pages. Any other article appears only on the page in its language, so the English page shows English articles only. On the other pages the English articles stand in a fold below the page's own articles. The fold starts closed, or open where the page has no article of its own. List an article once. `verify.py` checks these rules, not a second list, and refuses a language without a page. The order of the list is the order on the page. Names stand in centered rows of similar length (`pixelpicked.css`), so a new entry needs no new styles. Two articles from one source stay side by side when they share the same `pair` text, which screen readers announce; each can have a short `caption`, as on the French page (`press-fr.css`). The Japanese page loads `press-ja.css` for the typeface of 窓の杜. `listings` holds directories without a badge, such as GameBus on the Korean page. They follow the same rule under the badges, without the fold. Spectrum Meter shows its articles in its badge row, without the fold. BLE Finder and Skreela still use `textLinks`.
- For an app listed on Get Indie Apps, set `getIndieApps` in `apps.json` to the last part of its listing address and add it to the list in `verify.py`. The directory is in English and shows no public badge, so the app page in every language gets the same English text link. Only the BLE Finder intro has styles for it.
- For an app listed on APP NAVI, set `appNavi` in `apps.json` to the last part of its listing address. The badge appears on the app page in every language and links to the listing in that language, or in English where APP NAVI has no translation. Check first that the listing opens in all eight APP NAVI languages, then add it to the list in `verify.py`. Magnetometer and SOLWING 99 have their own intro without this badge.
- Put complete translated screenshot sets under `apps/assets/shots/<lower-case-code>/` with the same filenames as the default set. The generator checks for every image in a set before switching the whole gallery.
- For new locales check direction, punctuation, Play language codes and script checks in the generator and verifier. Test the menu and the longest headings on a narrow screen.
- `site-tags.html` holds the Search Console verification tag, which only the home pages carry.
- `analytics.html` holds the Google tag (gtag.js). The home, catalog and guide pages include it. Privacy pages omit it. Local previews also send page views, so filter the 127.0.0.1 hostname in reports or block the tag while testing.
- The menu shows the FAQ only on the pages of apps with questions or guides of their own: BLE Finder, Magnetometer, Skreela and apps with an `overview`.
- `apps/assets/` holds shared fonts, icons, screenshots, styles and interaction code. Home page overrides live in `css/home.css`.
- Play detail links identify catalog referrals with `utm_source=diamond_dave` and the app slug as campaign. Play Console reads these tags. The app's own Analytics only gets the encoded `referrer`, which repeats them. Spectrum Meter has the additional referral handling described below.

Check language switching, search, screenshots and contact form validation without sending test messages. If retiring an app, handle its old URLs separately. The generator does not delete existing files.

## Bing and other IndexNow search engines

`ca288db988bd2e8bf3c201045a972b41.txt` at the root proves ownership to
[IndexNow](https://www.indexnow.org/documentation), which passes addresses on to
Bing, Naver, Yandex and others. The key is public and has to stay online. After a
deploy, send the pages that were added or changed, and only those:

```sh
curl -sS -w '%{http_code}\n' https://api.indexnow.org/indexnow \
  -H 'Content-Type: application/json; charset=utf-8' \
  -d '{"host":"march-dave.github.io","key":"ca288db988bd2e8bf3c201045a972b41","urlList":["https://march-dave.github.io/apps/skreela/"]}'
```

200 or 202 means the addresses were received. It does not promise indexing. Google
is not part of IndexNow.

## AI referrals on the website

The shared deferred script `apps/assets/ai-referrals.js` runs before the individual
app helpers. The generator supplies the page, app slug and Play package ID.
The script uses the existing GA4 property. It does not add storage or accounts.

In a GA4 free-form exploration, use **Content group** for rows, **Event name**
for columns and **Event count** for values. Filter Event name with the regular
expression `^ai_(landing|app_view|play_click)$`. A row such as
`chatgpt.com / chef-scan` groups a service and the app. Add **Page path and
screen class** to see the specific guide and language. Use the built-in fields
`contentGroup`, `eventName`, `eventCount` and `pagePath` for Data API reports.

| Event | What it counts |
| --- | --- |
| `ai_landing` | External entries with a recognized AI source, including home and catalog entries. |
| `ai_app_view` | Opens of app pages and guides during that path, including direct arrivals. |
| `ai_play_click` | Activations of the app-specific Play button. Catalog clicks are credited to the app on the button. |

An arrival on a guide can trigger both the landing and the app view. An entry
on the homepage followed by a visit to Chef Scan counts as a home landing and a
Chef Scan view. Language switches can add views. Reloads and history traversal
are excluded from arrivals and views. Use the click event alone for the AI
outbound total. The existing BLE Finder, Spectrum Meter and Magnetometer click
events still count those same buttons across all sources.

The first nonempty `utm_source` or `ref` wins. Supported short names are
`chatgpt`, `gemini`, `perplexity`, `copilot` and `claude`. Their canonical
values are `chatgpt.com`, `gemini.google.com`, `perplexity.ai`,
`copilot.microsoft.com` and `claude.ai`. Untagged entries require a matching
HTTPS referrer domain or subdomain. The older `chat.openai.com` maps to
ChatGPT. Generic Google and Bing visits stay unclassified. AI traffic with no
signal is missed. Tagged links can be shared and do not prove an AI recommendation.

Only the recognized name travels in `ai_ref` on internal navigation. The next page
requires a same-origin referrer to accept it. No arbitrary URL, prompt, unique
ID or query is copied into the campaign. The Play tags use the service as
source, referral as medium, the app slug as campaign and `web-<page>` as
content. They also appear once inside the encoded Android referrer. Inspect Play
Console listing traffic under Ads and referrals by UTM source and campaign.
A website click does not establish a store visit, install or first open.

Privacy pages remain script-free. The standalone SumFall game only adds
campaign tags to the Play link for recognized visits and loads no GA4 tag.
The catalog's SumFall app page uses all three events. A direct AI link to Play
bypasses the website. Run `node --test _catalog/*.test.cjs` and the Python
verifier. Intercept analytics requests during browser tests.

## Spectrum Meter referrals

Use the public guide URL with a recognized source, for example
`https://march-dave.github.io/apps/spectrum-meter/?ref=fazier`.
Only Spectrum Meter guides load `apps/assets/spectrum-referrals.js`. It checks
`utm_source`, then `ref`, then a known referring domain. Use a key from
`channels` and add new outlets there before sharing links. A recognized source
survives a language switch. Unknown visits keep the original catalog link.
The script uses no tracking storage and copies only predefined values.

The Play button carries the source, medium and campaign both as Play Console
UTMs and inside the encoded Android `referrer`. The defaults for Fazier are
`fazier`, `referral` and `spectrum-meter`. Direct links to Google Play bypass
this guide and need their own tags.

- On the website GA4 property, filter by event name `spectrum_play_click`
  and group by Link URL. These clicks can include visits without installs.
- In Play Console, check store listing visitors and install clicks for Ads
  and referrals by UTM source. Small sources may fall under Other.
- In app GA4, check new users by first user source / medium. Counts can
  differ from clicks, especially when the user changes devices or never
  opens the app. Tags indicate attribution and cannot prove causation.

Run `node --test _catalog/spectrum-referrals.test.cjs` with Node 18+ in
addition to the catalog verifier when editing these links.

## BLE Finder

The 20 locale files supply the app guide, a local eligibility check and eight
task guides under each localized BLE Finder URL. Keep the stable English path
keys in `ble.GUIDES` and translate the titles, leads and practical tips in
`ble.guides` for every locale. Each task links back to the app guide and the local eligibility check.
The device-not-showing page covers an empty scan. The unnamed-device page
explains signal comparison with screenshot 02. Use the actual Android button
names for each supported locale. In the app language list, each language
links to the same guide in that language, except the current selection.
The check uses only predefined choices, without Bluetooth, location or storage.
All tutorials and FAQs remain readable without JavaScript.

A guide can open with the maker's own steps. Give its texts an `official`
block (heading, steps, note and the labels of two links), the heading `nearby`
for the BLE Finder steps and a list of `questions`, and add the maker's finder
to `ble.FINDERS`. A question can name a related guide in `topic`. English has
these texts for AirPods and Galaxy Buds. Compare each step with the maker's
current help page before you change or translate it. An optional `searchTitle`
replaces the title in search results, browser tabs and shared links. The
heading on the page and the links to it keep `title`.

The 1.2.3 screenshots are lossless WebP copies of the ad-free Android captures
with sample device names and signals. Use the lowercase website language code
in `apps/assets/ble-finder/<code>-123-<number>.webp`. The four images show
scan instructions (01), comparison (02), signal strength (03) and naming (04).
The 15 app languages are listed in `apps.json`. The five additional website
languages identify the English screenshots in the caption. Keep the images,
caption, button names and alternative text in sync when updating versions.

The catalog and BLE Finder pages preserve recognized sources when following
BLE Finder links or switching languages. Only approved source names are
forwarded. An ordinary visit keeps `diamond_dave`. Play links include campaign
`ble-finder`, page-specific `utm_content=web-…` and an encoded Play referrer.
Website event `ble_play_click` measures Play link clicks. Compare the link URL
with Play UTM reports and app first opens separately. Direct links to Play
bypass the website. Neither a click nor a UTM label proves an install.

Run `node --test _catalog/*.test.cjs` alongside the Python verifier.

## Magnetometer

Each language has one overview and eight linked question pages. Edit the
`magnetometer` section of each locale and keep the slugs in
`magnetometer.GUIDES` stable. The app UI supports seven languages. The gallery
and sensor settings use existing demo captures from the Android app, including
localized captures in Arabic, Spanish, Persian, French, Brazilian Portuguese
and Russian from store-assets/screenshots/1.2.0. Other pages use English
screens with a translated caption. Never describe demo values as measurements.

The interactive example is local. The angle is between two field vectors
of magnitude 50 µT. Their difference has magnitude 100 sin(angle/2) µT.
It illustrates the effect of orientation on a vector baseline. It neither
reads sensors nor simulates a particular object. The questions, answers,
references, navigation and Play links work without JavaScript.

An optional `overview` block adds the features, the steps, common questions
and a search title to the overview page. Only English has it. Check each
statement against the app and its Play listing.

Use the website GA4 event `magnetometer_play_click` and group by page path
or Link URL. Each Play URL carries `utm_campaign=magnetometer` and
`utm_content=web-<topic>` (or `web-overview`) in the query and the encoded
referrer. This event records outbound clicks. Check search impressions,
store traffic and first opens separately. Run the catalog verifier and
`node --test _catalog/*.test.cjs` before publishing.

## Skreela

The five guide routes in `skreela.py` share an overview and localized
instructions under `skreela/<code>.json`. Regenerate the full sitemap after
changes. The uncaptioned English UI images show a sample ticket, demonstration
edits and real Android controls. Keep the translated captions and alt text
aligned with the corresponding lossless 1080 × 2160 WebP files.

Use `https://march-dave.github.io/apps/skreela/one-handed-screenshot/?ref=youtube`
for the floating-button tutorial. Use the other guide slugs for the matching
topics. The optional source value accepts only youtube, instagram, reddit
or tiktok and travels between Skreela pages and languages. Recognized AI
sources keep the shared AI referral tags. The ordinary Play link uses
`utm_source=diamond_dave`, `utm_campaign=skreela` and a page-specific
`utm_content=web-<topic>` or `web-overview`. Tags are repeated in the encoded
Android referrer. The website event `skreela_play_click` counts outbound
activations. Measure Play traffic and installs separately. Run the Python
verifier and `node --test _catalog/*.test.cjs` after building.
