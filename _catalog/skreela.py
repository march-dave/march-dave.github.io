"""Skreela Android screenshot guides, shared by every catalog language."""
from functools import cache
from html import escape as e
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
# Guide URL -> (demo frame, icon).
GUIDES = {
    'screenshot-without-power-button': ('timer', 'M7 3H4v4 M17 3h3v4 M20 17v4h-3 M4 17v4h3 M12 7a5 5 0 1 0 .01 0 M12 10v2l2 1'),
    'shake-to-screenshot': ('shake', 'M9 4h6q2 0 2 2v12q0 2-2 2H9q-2 0-2-2V6q0-2 2-2M4 7v10 M1 9v6 M20 7v10 M23 9v6'),
    'blur-screenshot': ('edit', 'M4 4h6v6H4z M14 4h6v6h-6z M4 14h6v6H4z M14 14h2v2h-2z M18 18h2v2h-2z'),
    'one-handed-screenshot': ('bubble', 'M7 2h10q2 0 2 2v16q0 2-2 2H7q-2 0-2-2V4q0-2 2-2M13 9a3 3 0 1 0 .01 0M10 19h4'),
    'pause-screen-recording': ('record', 'M10 9v6 M14 9v6 M12 2a10 10 0 1 0 .01 0'),
}


@cache
def read(code):
    return json.loads((BASE/'skreela'/f'{code}.json').read_text(encoding='utf8'))


def screens(topic):
    keys = (topic,) if topic else ('one-handed-screenshot', 'blur-screenshot')
    return ['skreela/en-'+GUIDES[key][0]+'.webp' for key in keys]


def app_navi_badge(code):
    # APP NAVI offers one Chinese listing and a wider German badge.
    labels = {
        'en': 'Listed on APP NAVI', 'ko': 'APP NAVI에 게재됨',
        'ja': 'APP NAVI に掲載中', 'zh': '已收录于 APP NAVI',
        'es': 'Publicada en APP NAVI', 'de': 'Auf APP NAVI veröffentlicht',
        'hi': 'APP NAVI पर सूचीबद्ध', 'ar': 'مدرج في APP NAVI',
    }
    lang = code.split('-')[0]
    if lang not in labels:
        lang = 'en'
    width = 236 if lang == 'de' else 190
    return f"""<a id="appnavi" lang="{lang}" href="https://appnavi.dev/{lang}/apps/skreela-floating-screenshot/" target="_blank" rel="noopener noreferrer">
<img src="https://appnavi.dev/badge/{lang}-light.svg" alt="{labels[lang]}: Skreela: Floating Screenshot" width="{width}" height="44" referrerpolicy="no-referrer"></a>"""


def tamago_link(code):
    # Tamago lists the app in Japanese only and has no badge, so this is a text link.
    if code != 'ja':
        return ''
    return """<a id="tamago" data-locale-only href="https://tamago.atombase.app/product/skreela--my2faml1" target="_blank" rel="noopener noreferrer">
<span>掲載中</span> <strong>Tamago</strong></a>"""


def render(code, topic, home, images, badge, button, languages, listings, zoom, icon, tr):
    data = read(code)

    def photo(path):
        key = next(k for k,(name,_) in GUIDES.items() if path.endswith('-'+name+'.webp'))
        alt = data['guides'][key]['alt']
        return zoom('/apps/assets/'+path, 'Skreela · '+alt).replace(
            'loading="lazy"', 'width="1080" height="2160" decoding="async"')

    def entry(key):
        guide=data['guides'][key]
        return f"""<a class="sk-link" href="{home}{key}/" data-skreela-topic="{key}">
<svg aria-hidden="true" viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{GUIDES[key][1]}"/></svg>
<span><strong>{e(guide['title'])}</strong><span>{e(guide['lead'])}</span></span>{icon('right')}</a>"""

    links=''.join(entry(key) for key in GUIDES if key!=topic)
    topics=f'<section class="sk-topics" id="topics"><h2>{e(tr("questions"))}</h2><div>{links}</div></section>'
    brand=f'<div class="app-label">{badge}<bdi>Skreela</bdi><span>Android</span></div>'
    gallery=f'<figure><div class="sk-photos">{"".join(map(photo,images))}</div><figcaption>{e(data["caption"])}</figcaption></figure>'
    if not topic:
        return f"""<section class="sk-cover">
<div>{brand}<h1>{e(data['title'])}</h1>
<p>{e(data['lead'])}</p>
<div class="actions">{button}<a href="#topics" class="btn sub">{e(tr('how'))} ↓</a></div>
{languages}
{listings}</div>{gallery}</section>
<div class="sk-note"><span aria-hidden="true">i</span><p>{e(data['note'])}</p></div>{topics}"""
    story=data['guides'][topic]
    steps=''.join('<li>'+e(line)+'</li>' for line in story['steps'])
    return f"""<article class="sk-guide">
<div><a class="app-label" href="{home}">{badge}<bdi>Skreela</bdi>{icon('right')}</a>
<h1>{e(story['title'])}</h1><p class="sk-lead">{e(story['lead'])}</p>
<h2>{e(tr('start'))}</h2><ol>{steps}</ol>
<div class="sk-note"><span aria-hidden="true">i</span><p>{e(story.get('tip',data['note']))}</p></div>
<div class="actions">{button}</div>{languages}</div>
{gallery}</article>{topics}"""
