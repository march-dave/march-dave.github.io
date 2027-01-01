"""Generate the TechConsult Pro home pages and diamond-dave catalog. Python 3.10+."""
from html import escape as e
import json
from pathlib import Path
from urllib.parse import urlencode
import ble
import magnetometer
import skreela
import solwing

BASE = Path(__file__).resolve().parent
SITE = BASE.parent
OUT = SITE / 'apps'
DOMAIN = 'https://march-dave.github.io'
origin = DOMAIN + '/apps'
def read_json(name):
    return json.loads((BASE / f'{name}.json').read_text(encoding='utf8'))
ANALYTICS = (BASE / 'analytics.html').read_text(encoding='utf8')

languages = read_json('languages')
APP_LANGUAGE_NAMES = {**languages, 'pt':'Português', 'pl':'Polski'}
CODES = tuple(languages)
NAMES = tuple(languages.values())
PREFIX = tuple('' if code == 'en' else code.lower()+'/' for code in CODES)
LANGS = range(len(CODES))
PLAY = 'https://play.google.com/store/apps/'
DEVELOPER = PLAY + 'developer?id=diamond-dave'
order = read_json('order')
locales = [read_json('locales/'+code) for code in CODES]
data = read_json('apps')
search_words = read_json('search')
by_slug = {app['slug']: app for app in data}
assert set(by_slug)==set(order['apps']) and len(data)==len(by_slug)
assert set(search_words)==set(CODES) and all(set(words)=={'all',*by_slug} for words in search_words.values())
for code,locale in zip(CODES,locales):
    for section in ('ui','apps','faq','categories','ble','magnetometer'):
        # Only the longer Magnetometer overview is optional.
        assert set(locale[section])-{'overview'}==set(locales[0][section])-{'overview'}, (code, section)
    assert set(locale['ble']['guides'])==set(ble.GUIDES), code
    assert set(locale['magnetometer']['guides'])==set(magnetometer.GUIDES), code
    assert set(locale['apps'])==set(by_slug)
    assert set(locale['faq'])==set(order['faq'])
CATEGORIES = {k:[loc['categories'][k] for loc in locales] for k in locales[0]['categories']}
APPS = []
for slug,cat in order['apps'].items():
    text = [locale['apps'][slug] for locale in locales]
    APPS.append(dict(by_slug[slug],cat=cat,summary=[v['summary'] for v in text],how=[v['how'] for v in text]))
FAQ = order['faq']
def play_language(code):
    return {'zh-Hans':'zh_CN','zh-Hant':'zh_TW'}.get(code, code.replace('-','_'))

def screenshots(app,code):
    files = [f"{app['slug']}-{n}.webp" for n in range(1,app['count']+1)]
    folder = code.lower()+'/'
    if not all((OUT/'assets/shots'/folder/f).is_file() for f in files):
        folder=''
    return ['shots/'+folder+f for f in files]

def language_attributes(code):
    return f'lang="{code}"' + (' dir="rtl"' if code in ('ar','fa') else '')

def app_navi_badge(app,code):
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
    return f"""<a id="appnavi" lang="{lang}" href="https://appnavi.dev/{lang}/apps/{e(app['appNavi'])}/" target="_blank" rel="noopener noreferrer">
<img src="https://appnavi.dev/badge/{lang}-light.svg" alt="{labels[lang]}: {e(app['title'])}" width="{width}" height="44" referrerpolicy="no-referrer"></a>"""

def app_rater_badge(app):
    # AppRater serves the badge so that the recommendation count stays current.
    slug = e(app['appRater'])
    return f"""<a id="apprater" lang="en" dir="ltr" href="https://apprater.net/a/{slug}" target="_blank" rel="noopener noreferrer">
<img src="https://apprater.net/badge/{slug}.svg" alt="{e(app['name'])} on AppRater" width="202" height="44" referrerpolicy="no-referrer"></a>"""

def get_indie_apps_link(app):
    # The directory is in English and shows no public badge, so all languages share one text link.
    return f"""<a class="text-link" id="get-indie-apps" lang="en" dir="ltr" href="https://getindieapps.com/app/{e(app['getIndieApps'])}" target="_blank" rel="noopener noreferrer">
<span>Listed on</span> <strong>Get Indie Apps</strong></a>"""

BLE = by_slug['ble-finder']
assert APPS[0]['slug'] == BLE['slug']
ICONS = {
'right':'M4 12h16m-7-7 7 7-7 7',
'out':'M5 19 19 5M6 5h13v13',
'search':'M21 21l-5-5M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0',
'globe':'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M2 12h20M12 2c-5 5-5 15 0 20 5-5 5-15 0-20',
'play':'M8 5v14l11-7Z','back':'M20 12H4m7-7-7 7 7 7',
'bt':'m5 6 13 11-6 5V2l6 5L5 18',
'buds':'M9 6a3 3 0 1 0-3 3h1v8a1.5 1.5 0 0 0 3 0V6ZM15 6a3 3 0 1 1 3 3h-1v8a1.5 1.5 0 0 1-3 0V6Z',
'zoom':'M4 10V4h6M20 14v6h-6M4 4l6 6m10 10-6-6',
'close':'M6 6l12 12M18 6 6 18',
}
def icon(name):
    return f'<svg aria-hidden="true" class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="{ICONS[name]}"/></svg>'
def js(data):
    return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+'</script>'
def path(lang, slug):
    return PREFIX[lang]+(slug+'/' if slug else '')+'index.html'
def url(lang, slug):
    return origin+'/'+path(lang,slug).removesuffix('index.html')
def play(app, lang, topic=None):
    tags = dict(utm_source='diamond_dave',utm_medium='referral',utm_campaign=app['slug'])
    if app['slug'] in ('magnetometer','skreela'):
        tags['utm_content'] = 'web-'+(topic or 'overview')
    # Play Console reads the tags above, the app itself only the referrer.
    tags['referrer'] = urlencode(tags)
    return PLAY+'details?'+urlencode(dict(id=app['id'],hl=play_language(CODES[lang]),**tags))
def referral_script(page, app=None):
    target = f' data-app="{e(app["slug"])}" data-package-id="{e(app["id"])}"' if app else ''
    return f'<script src="/apps/assets/ai-referrals.js" data-page="{e(page)}"{target} defer></script>'

def switch(lang, href):
    options = ''
    for n in LANGS:
        current = ' aria-current="page"' if lang==n else ''
        options += f'<a dir="auto" lang="{CODES[n]}" hreflang="{CODES[n]}" href="{href(n)}"{current}>{NAMES[n]}</a>'
    short_name = {'id':'Indonesia','pt-BR':'Português'}.get(CODES[lang], NAMES[lang])
    return f'<details class="languages"><summary class="lang">{icon("globe")}{short_name}</summary><div>{options}</div></details>'

def write_privacy(lang, app):
    """Render a standalone, script-free policy with links only to available translations."""
    code = CODES[lang]
    slug = app['slug']
    route = slug + '/privacy'
    policy = (BASE/'privacy'/slug/f'{code}.html').read_text(encoding='utf8')
    heading = e(locales[lang]['ui']['privacy'])
    name = e(app['name'])
    alternates = f'<link rel="alternate" hreflang="x-default" href="{url(0,route)}">'
    options = ''
    for lc in app['privacyLanguages']:
        target = url(CODES.index(lc),route)
        alternates += f'<link rel="alternate" hreflang="{lc}" href="{target}">'
        current = ' aria-current="page"' if lc == code else ''
        options += f'<a lang="{lc}" hreflang="{lc}" href="{target.removeprefix(DOMAIN)}"{current}>{e(languages[lc])}</a>'
    dest = OUT/path(lang,route)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(f"""<!doctype html>
<html {language_attributes(code)}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} · {heading}</title>
<link rel="canonical" href="{url(lang,route)}">{alternates}
<link rel="icon" href="/apps/assets/icons/{slug}.webp">
<link rel="stylesheet" href="/apps/assets/style.css?v=22"><link rel="stylesheet" href="/apps/assets/privacy.css">
</head><body>
<main class="policy">
<div class="toolbar"><a class="back" href="/apps/{PREFIX[lang]}{slug}/">{icon('back')} {name}</a>
<nav>{options}</nav></div>
<div class="app-label"><img class="appicon" src="/apps/assets/icons/{slug}.webp" width="42" height="42" alt="{name}" aria-hidden="true">{name}</div>
<h1>{heading}</h1>
<p class="publisher">diamond-dave · <bdi>{e(app['id'])}</bdi></p>
{policy}</main></body></html>
""",encoding='utf8')

def write(lang, app=None, topic=None):
    def tr(key): return locales[lang]['ui'][key]
    code = CODES[lang]
    slug = app['slug'] if app else ''
    route = f'{slug}/{topic}' if topic else slug
    f = path(lang,route)
    locale = locales[lang]
    asset = '/apps/assets/'
    def link(target='',language=lang):
        return '/apps/'+path(language,target).removesuffix('index.html')
    home=link()
    guide=link('ble-finder')
    guide_title, guide_anchor = tr('guide'), 'guide'
    help_anchor = 'faq' if slug == 'ble-finder' else None
    # Pages with their own questions link to these from the menu.
    own_faq = 'overview' in (locale[slug] if slug == 'magnetometer' else locale['apps'].get(slug, {}))
    if slug in ('magnetometer','skreela') or own_faq:
        guide = link(slug)
        guide_title, guide_anchor, help_anchor = e(app['name']), 'main', 'faq' if own_faq else 'topics'
    # The other pages have no questions, and those about BLE Finder would not help there.
    help_link = f'<a href="{guide}#{help_anchor}">{tr("faq")}</a>' if help_anchor else ''
    def app_title(a, short=False):
        return locale['apps'][a['slug']].get('title', a['name'] if short else a['title'])
    def appicon(a):
        # Cards and headings already announce the app name. Image-only links use their own alt below.
        label = e(app_title(a, short=True))
        return f'<img class="appicon" src="{asset}icons/{a["slug"]}.webp" width="80" height="80" alt="{label}" aria-hidden="true">'
    def store(a,secondary=False):
        return f'<a class="btn {"sub" if secondary else "primary"}" href="{e(play(a,lang,topic))}">{tr("get")} {icon("out")}</a>'
    def review_badge(a):
        review = a.get('review')
        if not review:
            return ''
        label = tr('englishReview').format(publisher=review['publisher'])
        return (f'<a class="review-badge" href="{e(review["url"])}" target="_blank" rel="noopener noreferrer" title="{e(label)}">'
                f'<img src="{asset}badges/{e(review["badge"])}" width="180" height="56" alt="{e(label)}"></a>')
    def app_languages(a):
        supported = a.get('languages', [])
        if not supported:
            return ''
        def label(lc):
            name = f'<bdi data-language="{lc}" lang="{lc}">{e(APP_LANGUAGE_NAMES[lc])}</bdi>'
            if a['slug'] != 'ble-finder' or lc == code:
                return name
            return f'<a class="ble-language" href="{link(route, CODES.index(lc))}">{name}</a>'
        labels = ' · '.join(label(lc) for lc in supported)
        version = f' · <bdi dir="ltr">v{e(a["languagesSince"])}+</bdi>' if a.get('languagesSince') else ''
        return f'<details class="app-languages"><summary>{tr("appLanguages")} ({len(supported)}){version}</summary><p>{labels}</p></details>'
    def card(a, searchable=False):
        keywords = ''
        if searchable:
            words = [a['title'], a['summary'][0]]
            for index, source in ((lang, search_words[code]), (0, search_words['en'])):
                words += [CATEGORIES[a['cat']][index], *source['all'], *source[a['slug']]]
            keywords = f' data-keywords="{e(", ".join(dict.fromkeys(words)))}"'
        return f"""<article data-group="{a['cat']}"{keywords}>
<a class="card" href="{link(a['slug'])}">{appicon(a)} {icon('right')}
<h3>{e(app_title(a, short=True))}</h3>
<p>{e(a['summary'][lang])}</p></a></article>"""
    if not app:
        landing(lang,card)
    listings = app_navi_badge(app,code) if app and 'appNavi' in app and not topic else ''
    is_solwing = slug == 'solwing-99' and not topic
    hunt = slug in ('lunacycle','skreela','spectrum-meter','chef-scan') and not topic
    if hunt:
        listings += f"""<a id="producthunt" lang="en" dir="ltr" href="https://www.producthunt.com/posts/{slug}" target="_blank" rel="noopener noreferrer">
<svg width="30" height="30" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="16" fill="#da552f"/><path fill="white" fill-rule="evenodd" d="M10 8h8a6 6 0 0 1 0 12h-4v5h-4zm4 4v4h4a2 2 0 0 0 0-4z"/></svg>
<span>Launched on<strong>Product Hunt</strong></span></a>"""
    if app and 'appRater' in app and not topic:
        listings += app_rater_badge(app)
    # Sites that cover an app in one language and offer no badge get a text link.
    text_links = locale['apps'][slug].get('textLinks', []) if app and not topic else []
    for text_link in text_links:
        listings += f"""<a class="text-link" id="{e(text_link['id'])}" data-locale-only href="{e(text_link['url'])}" target="_blank" rel="noopener noreferrer">
<span>{e(text_link['label'])}</span> <strong>{e(text_link['name'])}</strong></a>"""
    get_indie_apps = app and 'getIndieApps' in app and not topic
    if get_indie_apps:
        listings += get_indie_apps_link(app)
    mango = locale['apps'][slug].get('mangomarket') if app and not topic else None
    if mango:
        label = locale['mangomarket']['label'].format(app=app['name'])
        listings = f"""
<a id="mangomarket" data-locale-only href="{e(mango)}" target="_blank" rel="sponsored noopener noreferrer">
<img src="{asset}badges/mangomarket.svg" width="202" height="44" alt="{e(label)}"></a>{listings}"""
    # Both have a dark intro. Other apps show these links below the instructions.
    if listings and slug in ('ble-finder','skreela'):
        listings = f'<div class="listing-badges">{listings}</div>'
    ble_locale = code if code in BLE['languages'] else 'en'
    def hero(main):
        small = appicon(BLE)+'BLE Finder'
        title = tr("headline")
        lead = tr("lead")
        primary = f'<a class="btn primary" href="{guide}">{tr("explore")} {icon("right")}</a>' if main else store(BLE)
        secondary = store(BLE,True) if main else f'<a class="btn sub" href="#guide">{tr("how")} ↓</a><a class="ble-jump" href="#check" hidden>{e(locale["ble"]["check"])} ↓</a>'
        alt=e(tr("strong"))
        inline, wide = ('', listings) if code == 'ja' else (listings, '')
        return f"""<section class="hero"><div class="hero-copy">
<div class="app-label">{small}</div><h1>{title}</h1><p>{lead}</p>
<div class="actions">{primary}{secondary}</div>{"" if main else app_languages(BLE)}{inline}</div>{wide}
<div class="stage"><div class="orbit" aria-hidden="true"><b></b><b></b><b></b><b></b></div>
<span class="token blue">{icon('bt')}</span><span class="token mint">{icon('buds')}</span>
<div class="phone"><img src="{asset}{ble.shot(ble_locale,'03')}" width="1080" height="1920" alt="{alt}"></div></div></section>"""
    def faq():
        parts=locales[lang]['faq']
        sections=[tr("find"),tr("signal"),tr("settings")]
        html=''
        for i,key in enumerate(FAQ):
            q,a=parts[key]['question'],parts[key]['answer']
            if i in [0,6,11]:
                html += '<h3>'+sections[[0,6,11].index(i)]+'</h3>'
            html+=f'<details id="{key}"><summary>{e(q)}</summary><p>{e(a)}</p></details>'
        return f'<section class="faq" id="faq"><h2>{tr("questions")}</h2>{html}</section>'
    dialog=f"""<dialog aria-label="{tr("shots")}"><div><button class="close" aria-label="{tr("close")}">{icon('close')}</button>
<div><button class="prev" aria-label="{tr("prev")}">{icon('back')}</button><output aria-live="polite"></output><button class="next" aria-label="{tr("next")}">{icon('right')}</button></div></div></dialog>"""
    def zoom(src,alt):
        return f'<a class="zoom" href="{src}" aria-label="{tr("zoom")} · {e(alt)}"><img src="{src}" loading="lazy" alt="{e(alt)}"><span>{icon("zoom")}</span></a>'
    def tutorial():
        steps=[
        ('01',tr("scan"), tr("scanBody")),
        ('03',tr("gauge"), tr("gaugeBody")),
        ('04',tr("save"), tr("saveBody"))]
        blocks=''.join(f'<figure>{zoom(asset+ble.shot(ble_locale,n),"BLE Finder · "+h)}<figcaption><h3><span>0{i}</span>{h}</h3><p>{b}</p></figcaption></figure>' for i,(n,h,b) in enumerate(steps,1))
        conditions=tr("conditions")
        return f"""<section class="steps" id="guide"><h2>{tr("guideTitle")}</h2>
<p>{conditions}</p><div class="gallery">{blocks}</div>
<p class="version">{tr("version")}</p>
<a class="watch" href="https://www.youtube.com/watch?v={tr("video")}">{icon('play')}{tr("watch")} {icon('out')}</a></section>"""
    def demo():
        return f"""<section class="demo" id="signal">
<div><h2>{tr("strength")}</h2>
<p>{tr("demo")}</p>
<label for="rssiInput">{tr("sample")} <output dir="ltr" id="dbm" for="rssiInput">−58 dBm</output></label>
<input dir="ltr" type="range" id="rssiInput" min="-100" max="-40" value="-58" step="1">
<div class="ends" dir="ltr"><span>−100 dBm</span><span>−40 dBm</span></div></div>
<div dir="ltr" class="meter" aria-hidden="true"><div><b>70</b><span> / 100</span></div></div></section>"""
    def overview(copy):
        # Steps, features and common questions for the languages that have these texts.
        def rows(key):
            return ''.join(f'<li>{e(row)}</li>' for row in copy[key])
        def outside(link):
            return f'<a class="watch" href="{e(link["url"])}">{e(link["label"])} {icon("out")}</a>' if link else ''
        questions = ''.join(f'<div><h3>{e(q["question"])}</h3><p>{e(q["answer"])}</p>{outside(q.get("link"))}</div>'
                            for q in copy['questions'])
        return f"""
<section class="app-use">
<div><h2>{e(copy['use'])}</h2><ol>{rows('steps')}</ol></div>
<div><h2>{e(copy['shows'])}</h2><ul>{rows('points')}</ul></div>
</section>
<section class="app-questions" id="faq"><h2>{tr('questions')}</h2><div>{questions}</div></section>"""
    ld=[]
    free_use = more = None
    if not app:
        title=tr("catalog")
        description=tr("catalogDesc")
        categories=''.join(f'<button type="button" data-category="{k}" aria-pressed="{str(k=="all").lower()}">{name[lang]}</button>' for k,name in CATEGORIES.items())
        cards=''.join(card(a,searchable=True) for a in APPS)
        label=tr("search")
        body=hero(True)+f"""<section class="catalog" id="apps">
<h2>{tr("browse")} <span id="results" aria-live="polite">{len(APPS)}</span></h2>
<div class="controls" hidden><label>{icon('search')}<input type="search" id="search" maxlength="100" placeholder="{label}" aria-label="{label}"></label>
<div class="filters" role="group" aria-label="{tr("categories")}">{categories}</div></div>
<div class="cards" id="catalog">{cards}</div>
<div hidden id="empty">{tr("empty")} <button>{tr("clear")}</button></div></section>"""
        ld=[{'@context':'https://schema.org','@type':'Organization','name':'diamond-dave','sameAs':DEVELOPER},
           {'@context':'https://schema.org','@type':'ItemList','itemListElement':[dict({'@type':'ListItem'}, position=i,name=app_title(a),url=url(lang,a['slug']) if origin else link(a['slug'])) for i,a in enumerate(APPS,1)]}]
    else:
        display_name=app_title(app, short=True)
        name=e(display_name)
        images=screenshots(app,code)
        description=app['summary'][lang]
        if slug=='ble-finder':
            title=tr("bleTitle")
            description=overview_description=tr("bleDesc")
            images = [ble.shot(ble_locale, n) for n in ('01','03','04')]
            if topic:
                images = [ble.shot(ble_locale, ble.GUIDES[topic][1])]
                copy = locale['ble']['guides'][topic]
                title = copy.get('searchTitle', copy['title'])+' | BLE Finder'
                description = copy['lead']
                body = ble.article(locale, ble_locale, topic, guide, store(BLE), app_languages(BLE), zoom, icon, demo)
                body += ble.topics(locale, guide, icon, topic)
            else:
                body = hero(False)+ble.topics(locale, guide, icon)+ble.check(locale)+tutorial()+demo()+faq()
        elif slug=='skreela':
            product = skreela.read(code)
            copy = product['guides'][topic] if topic else product
            title = copy['title']+' | Skreela'
            description = copy['lead']
            overview_description = product['lead']
            images = skreela.screens(topic)
            body = skreela.render(code,topic,guide,images,appicon(app),store(app),app_languages(app),listings,zoom,icon,tr)
        elif slug=='magnetometer':
            m = locale['magnetometer']
            title = m.get('overview', {}).get('searchTitle', 'Magnetometer | '+m['headline'])
            description = m['intro']
            overview_description = m['intro']
            if topic=='sensor-check':
                screen_code = code.lower() if code in app['languages'] else 'en'
                images.append(f'magnetometer/{screen_code}-sensor.webp')
            body = magnetometer.render(locale,topic,guide,images,appicon(app),store(app),app_languages(app),zoom,icon)
            if topic:
                copy = m['guides'][topic]
                title, description = copy['title']+' | Magnetometer', copy['lead']
                images = [images[magnetometer.GUIDES[topic][0]]]
        else:
            details = locale['apps'][slug]
            title = details.get('pageTitle') or f"{display_name} · {details.get('tagline') or description.rstrip('.。।')}"
            intro = details.get('intro', description)
            start = f'<h2>{tr("start")}</h2><p>{e(app["how"][lang])}</p>'
            more = details.get('overview')
            if more:
                # The numbered steps replace the short instructions.
                description, start = intro, ''
            free_use = details.get('freeUse')
            offer = ''
            if free_use:
                offer = f'<p class="free-use"><strong>{e(free_use["heading"])}</strong>{e(free_use["text"])}</p>'
                description = f'{intro} {free_use["heading"]}. {free_use["text"]}'
            labels = details.get('screenLabels', [f'{tr("screen")} {i}' for i in range(1,len(images)+1)])
            gallery=''.join(zoom(asset+image,f'{display_name} · {label}') for image,label in zip(images,labels,strict=True))
            film_jump = film_panel = ''
            if is_solwing:
                film_jump, film_panel = solwing.render(code, asset, icon)
            launch_badge = ''
            if slug == 'spectrum-meter' and code == 'en':
                launch_badge = (
                    '<a class="fazier" href="https://fazier.com" target="_blank" rel="sponsored noopener noreferrer">'
                    '<img src="https://fazier.com/api/v1//public/badges/launch_badges.svg?badge_type=launched&amp;theme=light" '
                    'width="120" height="51" alt="Launched on Fazier" referrerpolicy="no-referrer"></a>'
                )
            elif slug == 'spectrum-meter' and code == 'ja':
                # IDEAVALU serves the badge so that the Boost count and ranking stay current.
                launch_badge = (
                    '<a href="https://www.ideavalu.com/p/spectrum-meter" target="_blank" rel="noopener noreferrer">'
                    '<img src="https://www.ideavalu.com/badge/spectrum-meter.svg" width="224" height="56" '
                    'alt="Spectrum Meter - IDEAVALUで掲載中" referrerpolicy="no-referrer"></a>'
                )
            # Keep the SOLWING links in the intro, with room to span both columns.
            wide_links = ''
            if is_solwing:
                product_links = ''
                wide_links = solwing.render_links(code, app['press'])
            else:
                product_links = listings + review_badge(app)
                for press in app.get('press', []):
                    product_links += f"""
<a class="press-link" id="{e(press['id'])}" lang="en" dir="ltr" href="{e(press['url'])}" target="_blank" rel="noopener noreferrer">
<span>Featured in</span> <strong>{e(press['publisher'])}</strong></a>"""
                product_links += launch_badge
                if product_links:
                    product_links = f'<div class="product-links">{product_links}</div>'
            body=f"""<section class="product"><div class="product-text">{appicon(app)}
<p class="eyebrow">{CATEGORIES[app['cat']][lang]} &nbsp; / &nbsp; Android</p><h1>{name}</h1>
<p class="intro">{e(intro)}</p>{offer}{store(app)}{film_jump}{app_languages(app)}
{start}{product_links}</div>{wide_links}
<div class="screens">{gallery}</div></section>{film_panel}{overview(more) if more else ''}"""
        if slug=='sumfall-10':
            body=body.replace('</div>\n<div class="screens">',f'<a class="watch" href="/sumfall/">{tr("playGame")} {icon("right")}</a></div>\n<div class="screens">')
        # The leading app of the category, then the apps after this one, starting again at the top,
        # so that every app is recommended on some pages.
        here=APPS.index(app)
        same=[a for a in APPS[here+1:]+APPS[:here] if a['cat']==app['cat']]
        lead=min(same,key=lambda a:(a['slug']!=order['lead'].get(app['cat']),APPS.index(a)),default=None)
        same.sort(key=lambda a:a is not lead)
        related=(same+[a for a in APPS if a['cat']!=app['cat']])[:4]
        if slug=='magnetometer':
            related = [item for item in APPS if item['slug'] in ('ble-finder','spectrum-meter','course-compass','ar-measure-toolbox')]
        privacy = app['privacy']
        policy_label = f'{name} · {tr("privacy")}'
        policy_icon = icon('out')
        if 'privacyLanguages' in app:
            policy_icon = icon('right')
            if code in app['privacyLanguages']:
                privacy = link(slug+'/privacy')
            else:
                policy_label = f'<span>{policy_label} <bdi lang="en">(English)</bdi></span>'
        body=f'<a class="back" href="{home}#apps">{icon("back")} {tr("all")}</a>'+body+f"""
<div class="legal"><a href="{e(privacy)}">{policy_label} {policy_icon}</a></div>
<section class="related"><h2>{tr("more")}</h2><div class="cards">{''.join(map(card,related))}</div></section>{dialog}"""
        notice=locales[lang]['apps'][slug].get('smartphonologyNotice')
        if notice:
            body+=f"""
<aside class="legal" id="smartphonology" data-locale-only>
<a href="https://www.smartphonology.it/" aria-describedby="smartphonology-note">Smartphonology {icon('out')}</a>
<small id="smartphonology-note">{e(notice)}</small></aside>"""
        base=url(0,'')+'assets/' if origin else asset
        ld=[{'@context':'https://schema.org','@type':'MobileApplication','operatingSystem':'Android','name':app_title(app),'description':description,'inLanguage':code,'image':base+'icons/'+slug+'.webp','author':{'@type':'Organization','name':'diamond-dave'},'downloadUrl':PLAY+'details?id='+app['id'],'screenshot':[base+image for image in images]}]
        if topic:
            ld[0]['description'] = overview_description
            ld.append({'@context':'https://schema.org','@type':'Article','headline':copy['title'],
                       'description':description, 'inLanguage':code, 'url':url(lang,route),
                       'about':{'@type':'MobileApplication','name':app['title'],'operatingSystem':'Android'},
                       'image':base+images[0]})
            ld.append({'@context':'https://schema.org','@type':'BreadcrumbList',
                       'itemListElement':[{'@type':'ListItem','position':pos,'name':label,'item':url(lang,dest)}
                         for pos,(label,dest) in enumerate(((tr('apps'),''),(app['name'],slug),(copy['title'],route)),1)]})
    head=''
    if origin:
        head=f'<link rel="canonical" href="{e(url(lang,route))}"><meta property="og:url" content="{e(url(lang,route))}"><meta property="og:image" content="{e(origin)}/assets/icons/{slug or "ble-finder"}.webp">'
        head+=''.join(f'<link rel="alternate" hreflang="{lc}" href="{e(url(n,route))}">' for n,lc in [*enumerate(CODES),(0,'x-default')])
    # The catalog's Play button promotes BLE Finder, but a catalog landing
    # should not count as a visit to BLE Finder.
    head += referral_script((topic or 'overview') if app else 'catalog', app or BLE)
    if slug == 'ble-finder':
        guide_version = 3 if code == 'ja' and not topic else 2
        head += f'<link rel="stylesheet" href="{asset}ble-finder/guide.css?v=4"><script defer src="{asset}ble-finder/guide.js?v={guide_version}"></script>'
    if not slug or slug == 'ble-finder':
        head += f'<script defer src="{asset}ble-finder/referrals.js?v=2"></script>'
    if slug in ('magnetometer','skreela'):
        head += f'<link rel="stylesheet" href="{asset}{slug}/guide.css"><script src="{asset}{slug}/guide.js" defer></script>'
        if topic:
            ld[1]['author'] = ld[0]['author']
    if free_use:
        head += f'<link rel="stylesheet" href="{asset}free-use.css">'
    if more:
        head += f'<link rel="stylesheet" href="{asset}overview.css?v=1">'
    if app and 'press' in app:
        head += f'<link rel="stylesheet" href="{asset}press.css?v=5">'
    if listings or is_solwing:
        head += f'<link rel="stylesheet" href="{asset}badges/listings.css?v=6">'
    if text_links or get_indie_apps:
        version = {('en', 'skreela'): 6, ('ja', 'skreela'): 8, ('ja', 'ble-finder'): 9}.get((code, slug), 4)
        head += f'<link rel="stylesheet" href="{asset}badges/text-link.css?v={version}">'
    if is_solwing:
        head += f'<link rel="stylesheet" href="{asset}badges/pixelpicked.css?v=10">'
        if code in ('ja', 'fr'):
            version = 3 if code == 'fr' else 2
            head += f'<link rel="stylesheet" href="{asset}badges/press-{code}.css?v={version}">'
        head += f'<link rel="stylesheet" href="{asset}solwing-99/film.css?v=3"><script defer src="{asset}solwing-99/film.js?v=3"></script>'
    if slug == 'spectrum-meter':
        head += f'<script src="{asset}spectrum-referrals.js?v=2" defer></script>'
    # Preserve the temporary ownership marker from the Japanese Skreela overview on rebuild.
    verification = '<small>yk-bb1e433d</small>' if code == 'ja' and route == 'skreela' else ''
    # Developer verification on the canonical English game page only.
    footer_extra = '<a href="https://imho.run/" rel="nofollow noreferrer">imho.run</a>' if is_solwing and code == 'en' else ''
    root=OUT/f
    root.parent.mkdir(parents=True,exist_ok=True)
    root.write_text(f"""<!doctype html>
<html {language_attributes(code)}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(description)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:type" content="{"article" if topic and slug in ("magnetometer", "skreela") else "website"}">
{head}<link rel="icon" href="{asset}mark.svg"><link rel="preload" href="{asset}dm.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="{asset}style.css?v=22"><script src="{asset}site.js?v=24" defer></script>{''.join(map(js,ld))}
{ANALYTICS}</head>
<body><a class="skip" href="#main">{tr("skip")}</a>
<header><div class="wrap"><a class="brand" href="{home}"><img src="{asset}mark.svg" width="32" height="32" alt="diamond-dave" aria-hidden="true">diamond-dave</a>
<nav><a href="{home}#apps">{tr("apps")}</a><a href="{guide}#{guide_anchor}">{guide_title}</a>{help_link}</nav>
<div class="links">{switch(lang,lambda n: link(route,n))}
<a class="play" href="/{PREFIX[lang]}">TechConsult Pro {icon('out')}</a></div></div></header>
<main id="main" class="wrap">{body}</main><footer><div class="wrap"><strong>© diamond-dave</strong>{verification}<a href="/{PREFIX[lang]}">TechConsult Pro</a><a href="/sumfall/">SumFall 10</a><a href="{home}#apps">{tr("all")}</a><a href="{DEVELOPER}&amp;hl={play_language(code)}">Google Play {icon('out')}</a>{footer_extra}</div></footer></body></html>""",encoding='utf8')

def landing(lang, card):
    def tr(key): return locales[lang]['ui'][key]
    code = CODES[lang]
    prefix = PREFIX[lang]
    catalog = '/apps/'+prefix
    canonical = DOMAIN+'/'+prefix
    langs = ''.join(f'<link rel="alternate" hreflang="{lc}" href="{DOMAIN}/{PREFIX[n]}">' for n,lc in [*enumerate(CODES),(0,'x-default')])
    services = ['cloud','mobile','digital','data','infrastructure','development']
    service_text = ''.join(f'<div><h3>{tr(k)}</h3><p>{tr(k+"Body")}</p></div>' for k in services)
    options = ''.join(f'<option value="{k}">{tr(k)}</option>' for k in services)
    fields = ''.join(f'<label for="{k}">{tr(k)}{" *" if k!="company" else ""}<input id="{k}" name="{k}" type="{kind}" autocomplete="{auto}" {"required" if k!="company" else ""}></label>'
                     for k,kind,auto in [('firstName','text','given-name'),('lastName','text','family-name'),('email','email','email'),('company','text','organization')])
    featured_apps = APPS[:4]
    if code == 'en':
        clap_finder = next(app for app in APPS if app['slug'] == 'clap-finder')
        featured_apps.insert(1, clap_finder)
    featured = ''.join(card(app) for app in featured_apps)
    art = ''.join(f'<a href="{catalog}{slug}/"><img src="/apps/assets/icons/{slug}.webp" width="110" height="110" alt="{e(by_slug[slug]["name"])}"></a>'
                  for slug in ('chef-scan','flight-beacon','course-compass','tunowave-radio','ble-finder','ar-measure-toolbox','sumfall-10','echonote','vibe-edgeaura'))
    schema = {'@context':'https://schema.org','@type':'Organization','name':'TechConsult Pro','url':DOMAIN+'/'}
    output = SITE / prefix / 'index.html'
    output.parent.mkdir(exist_ok=True)
    output.write_text(f"""<!doctype html>
<html {language_attributes(code)}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{tr('homeTitle')}</title><meta name="description" content="{tr('intro')}">
<link rel="canonical" href="{canonical}">{langs}
<meta property="og:title" content="{tr('homeTitle')}"><meta property="og:description" content="{tr('intro')}">
<meta property="og:type" content="website"><meta property="og:url" content="{canonical}">
<link rel="icon" href="/apps/assets/mark.svg"><link rel="preload" href="/apps/assets/dm.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="/apps/assets/style.css?v=22"><link rel="stylesheet" href="/css/home.css?v=22">
{referral_script("home")}<script src="/apps/assets/site.js?v=24" defer></script>{js(schema)}
{(BASE/'site-tags.html').read_text()}
{ANALYTICS}</head>
<body><a class="skip" href="#main">{tr("skip")}</a>
<header><div class="wrap"><a class="brand" href="/{prefix}"><img src="/apps/assets/mark.svg" width="32" height="32" alt="TechConsult Pro" aria-hidden="true">TechConsult Pro</a>
<nav><a href="{catalog}#apps">{tr("apps")}</a><a href="/sumfall/">SumFall 10</a><a href="#services">{tr("services")}</a><a href="#about">{tr("about")}</a><a href="#contact">{tr("contact")}</a></nav>
{switch(lang,lambda n: '/'+PREFIX[n])}</div></header>
<main id="main" class="wrap">
<section class="hero" id="home"><div class="hero-copy"><h1>{tr("hero")}</h1><p>{tr("intro")}</p>
<div class="actions"><a class="btn primary" href="{catalog}#apps">{tr("browse")} {icon("right")}</a><a class="btn sub" href="#contactForm">{tr("contact")} {icon("out")}</a></div></div>
<div class="art"><div>{art}</div></div></section>
<section id="mobile-apps"><div class="row-title"><h2>{tr("featured")}</h2><a class="watch" href="{catalog}#apps">{tr("all")} ({len(APPS)}) {icon("right")}</a></div>
<div class="cards">{featured}</div>
<div class="quick"><a href="{catalog}ble-finder/#guide">{tr("guide")} {icon("right")}</a><a href="/sumfall/">SumFall 10 · {tr("playGame")} {icon("right")}</a><a href="{DEVELOPER}&amp;hl={play_language(code)}">Google Play {icon("out")}</a></div></section>
<section id="services"><h2>{tr("services")}</h2><div class="services">{service_text}</div></section>
<section id="about"><div><h2>{tr("about")}</h2><p>{tr("bio")}</p></div>
<div id="expertise"><h3>{tr("expertise")}</h3><p dir="ltr">AWS · Azure · Google Cloud · IBM Cloud<br>Python · Java · C# · TypeScript · Go · Rust · SQL<br>React Native · Flutter · Docker · Kubernetes<br>GitLab CI/CD · Jenkins · Terraform · Ansible</p></div></section>
<section id="contact"><div><h2>{tr("contact")}</h2><a class="watch" dir="ltr" href="tel:+16468835297">+1 (646) 883-5297</a></div>
<div id="contactForm"><form id="contactFormSubmit" action="https://formspree.io/f/mjkrrewo" method="POST">
{fields}<div class="wide select-field"><label for="service">{tr("service")}</label><select id="service" name="service"><option value="">{tr("service")}</option>{options}</select></div>
<label class="wide" for="message">{tr("message")} *<textarea id="message" name="message" rows="5" required></textarea></label>
<button type="submit" class="btn primary wide" id="submitBtn">{tr("send")} {icon("right")}</button></form></div></section></main>
<footer><div class="wrap"><strong>© TechConsult Pro</strong><a href="{catalog}">diamond-dave</a><a href="#services">{tr("services")}</a><a href="#contact">{tr("contact")}</a></div></footer>
</body></html>""",encoding='utf8')

def write_sitemap(filename, urls):
    items = ''.join(f'  <url><loc>{e(loc)}</loc></url>\n' for loc in sorted(urls))
    (SITE/filename).write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + items + '</urlset>\n', encoding='utf8')

# Older links and cached pages still reference the language-specific poster URLs.
film_dir = OUT / 'assets' / 'solwing-99'
poster = (film_dir / 'pilot.jpg').read_bytes()
for locale in solwing.FILMS:
    (film_dir / f'{locale}.jpg').write_bytes(poster)

topics = {'ble-finder':ble.GUIDES, 'magnetometer':magnetometer.GUIDES, 'skreela':skreela.GUIDES}
locations = [DOMAIN+'/sumfall/']
for lang in LANGS:
    write(lang)
    locations.extend([DOMAIN+'/'+PREFIX[lang],url(lang,'')])
    for app in APPS:
        write(lang,app)
        locations.append(url(lang,app['slug']))
        if CODES[lang] in app.get('privacyLanguages', []):
            write_privacy(lang,app)
            locations.append(url(lang,app['slug']+'/privacy'))
        for topic in topics.get(app['slug'], ()):
            write(lang,app,topic)
            locations.append(url(lang,app['slug']+'/'+topic))
write_sitemap('sitemap.xml', locations)
english = CODES.index('en')
app_locations = [url(english, app['slug']) for app in APPS[:15]]
write_sitemap('sitemap-apps.xml', app_locations)
print(f'{len(APPS)} apps, {len(CODES)} languages, {len(locations)} sitemap entries, {len(app_locations)} English app entries')
