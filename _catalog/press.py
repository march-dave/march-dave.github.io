"""Articles about an app: one list and one rule for every language page.

press.json names each article once, with the language it is written in. The page
follows from that language:
- An English article appears on all pages. The English page shows only these. On the
  other pages they stand in a fold below the articles in the page's own language.
- Any other article appears only on the page in its language.
- The fold starts closed, or open where the page has no article of its own.

`listings` holds directories without a badge, such as GameBus. They follow the same
rule without the fold.
"""
from html import escape as e
from itertools import groupby
import json
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parent/'press.json').read_text(encoding='utf8'))

# The heading above the articles and the label of the English fold.
LABELS = {
    'en': ('Featured in', 'Articles in English'),
    'ko': ('언론 보도', '영어 기사'),
    'ja': ('メディア掲載', '英語の記事'),
    'zh-Hans': ('媒体报道', '英文报道'),
    'zh-Hant': ('媒體報導', '英文報導'),
    'es': ('En la prensa', 'Artículos en inglés'),
    'pt-BR': ('Na imprensa', 'Artigos em inglês'),
    'fr': ('Dans la presse', 'Articles en anglais'),
    'de': ('In der Presse', 'Artikel auf Englisch'),
    'it': ('Rassegna stampa', 'Articoli in inglese'),
    'id': ('Liputan media', 'Artikel berbahasa Inggris'),
    'hi': ('मीडिया कवरेज', 'अंग्रेज़ी में लेख'),
    'ar': ('التغطية الإعلامية', 'مقالات بالإنجليزية'),
    'tr': ('Basında', 'İngilizce yazılar'),
    'ro': ('În presă', 'Articole în engleză'),
    'hu': ('Sajtómegjelenések', 'Angol nyelvű cikkek'),
    'ru': ('В прессе', 'Статьи на английском'),
    'th': ('ข่าวจากสื่อ', 'บทความภาษาอังกฤษ'),
    'vi': ('Báo chí', 'Bài viết tiếng Anh'),
    'fa': ('بازتاب در رسانه‌ها', 'مقاله‌های انگلیسی'),
}


def select(slug, code, kind='articles'):
    """Return what a page shows: entries in its own language, then the English ones."""
    entries = DATA.get(slug, {}).get(kind, [])
    for item in entries:
        assert item['lang'] in LABELS, f'{item["id"]}: no page is written in {item["lang"]}'
    own = [item for item in entries if item['lang'] == code != 'en']
    return own, [item for item in entries if item['lang'] == 'en']


def link(item, lead=''):
    if 'caption' in item:
        lead += f'<small>{e(item["caption"])}</small>'
    # The language menu keeps an anchor only when the other pages have it too.
    local = '' if item['lang'] == 'en' else 'data-locale-only '
    return (
        f'<a class="press-link" id="{e(item["id"])}" lang="{item["lang"]}" dir="ltr" '
        f'{local}href="{e(item["url"])}" '
        f'target="_blank" rel="noopener noreferrer">{lead}<strong>{e(item["publisher"])}</strong></a>'
    )


def links(items):
    """Neighbours with the same `pair` text come from one source and stay side by side."""
    rows = []
    for pair, group in groupby(items, key=lambda item: item.get('pair')):
        row = '\n'.join(map(link, group))
        rows.append(f'<span class="press-pair" role="group" aria-label="{e(pair)}">{row}</span>' if pair else row)
    return '\n'.join(rows)


def render(slug, code):
    title, label = LABELS[code]
    own, english = select(slug, code)
    parts = [links(own)] if own else []
    if english and code == 'en':
        parts.append(links(english))
    elif english:
        parts.append(f"""<details class="press-english"{'' if own else ' open'}>
<summary>{e(label)} ({len(english)})</summary>
{links(english)}
</details>""")
    if not parts:
        return ''
    articles = '\n'.join(parts)
    return f"""<div class="press-links" role="group" aria-labelledby="coverage-title">
<span class="link-title" id="coverage-title">{e(title)}</span>
{articles}
</div>"""


def render_listings(slug, code):
    own, english = select(slug, code, 'listings')
    if not own + english:
        return ''
    return f"""
<span class="press-links">
{links(own + english)}
</span>"""
