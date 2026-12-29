"""Localized BLE Finder pages. Screenshots use the Android UI language when available."""
from html import escape as e

# topic: icon path, screenshot, relevant FAQs, optional manufacturer's instructions
GUIDES = {
    'galaxy-buds': ('M12 8C8 2 2 6 3 12s8 6 9 1c1 5 8 7 9-1s-5-10-9-4ZM6 10h1m10 0h1', '01', ('earbuds','missing'),
                    ('Samsung', 'https://www.samsung.com/us/support/answer/ANS10003616/')),
    'airpods-android': ('M8 12a5 5 0 1 1 3-5v11a2 2 0 0 1-4 0v-6M16 5a4 4 0 0 1 0 8v6a1.5 1.5 0 0 0 3 0v-7', '03', ('pair','gps'),
                         ('Apple', 'https://support.apple.com/guide/airpods/find-your-airpods-dev8e8b93d71/web')),
    'one-earbud': ('M10 13a5 5 0 1 1 5-5v11a2 2 0 1 1-4 0v-6h-1ZM8 7v2m10-4q3 3 0 6', '03', ('name','direction'), None),
    'smartwatch': ('M8 5l1-3h6l1 3M8 19l1 3h6l1-3M8 5h8q3 0 3 3v8q0 3-3 3H8q-3 0-3-3V8q0-3 3-3m4 4v3l2 1', '04', ('fitness','off'),
                   ('Google · Wear OS', 'https://support.google.com/wearos/answer/9377785')),
    'signal-strength': ('M4 20v-3m5 3v-7m6 7V9m5 11V4', '03', ('fluctuations','distance'), None),
    'device-not-showing': ('M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM15 15l6 6M10 7v3m0 3h.01', '01', ('permissions','off'), None),
    'unnamed-device': ('M4 20V8m-3 3 3-3 3 3m5-7v16m5-9 3 3 3-3m-3 3V4', '02', ('name','saved'), None),
    'free-scanner': ('M6 12h2l2-4 4 8 2-4h2M3 8V4h4m10 0h4v4m0 8v4h-4M7 20H3v-4', '01', ('permissions','price'), None),
}
# The maker's own finder, for guides whose texts begin with the maker's steps.
FINDERS = {
    'galaxy-buds': 'https://samsungfind.samsung.com/',
    'airpods-android': 'https://www.icloud.com/find',
}


def shot(code, number):
    return f'ble-finder/{code.lower()}-123-{number}.webp'


def check(locale):
    b = locale['ble']
    def field(key, options):
        def label(value):
            return value if value in ('Galaxy Buds', 'AirPods') else b[value]
        labels = ''.join(f'<option value="{value}">{e(label(value))}</option>' for value in options)
        hidden = ' hidden' if key == 'case' else ''
        return (f'<div class="select-field"{hidden}><label for="check-{key}">{e(b[key])}</label><select id="check-{key}" required>'
                f'<option disabled selected value="">—</option>{labels}</select></div>')

    choices = ('yes', 'no', 'unsure')
    questions = (field('device', ('Galaxy Buds','AirPods','earbud','watch','other')) +
                 field('power', choices) + field('case', choices) + field('near', choices))
    advice = {key:b[key] for key in ('ready','away','closed','maybe')}
    advice['off'] = locale['faq']['off']['answer']
    results = ''.join(f'<p hidden data-outcome="{key}">{e(text)}</p>' for key,text in advice.items())
    return f"""
<section id="check" class="ble-check" aria-labelledby="check-title" hidden>
<div><h2 id="check-title">{e(b["check"])}</h2><p>{e(b["note"])}</p></div>
<div><form autocomplete="off">{questions}
<div class="check-actions"><button class="btn primary" type="submit">{e(b["go"])}</button>
<button type="reset">{e(b["reset"])}</button></div></form>
<div class="check-result" tabindex="-1" role="status" hidden>{results}<a class="watch"></a></div></div>
</section>"""


def topics(locale, guide, icon, current=None):
    b = locale['ble']
    cards = []
    for key, (path, *_) in GUIDES.items():
        if key == current:
            continue
        title = b['guides'][key]['title']
        cards.append(f"""<a data-topic="{key}" href="{guide}{key}/">
<svg class="i" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor"
stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8"><path d="{path}"/></svg>
<span>{e(title)}</span>{icon("right")}</a>""")
    return (f'<section class="ble-topics" id="topics"><h2>{e(b["topics"])}</h2>'
            f'<div>{"".join(cards)}</div></section>')


def text(value):
    # Automatic hyphenation would add a hyphen to the address at the end of a line.
    return e(value).replace('iCloud.com/find', '<span class="ble-address">iCloud.com/find</span>')


def numbered(steps):
    items = ''
    for html in map(text, steps):
        # Each step is a flex row, so a step with markup needs a box of its own.
        items += f'<li><span>{html}</span></li>' if '<' in html else f'<li>{html}</li>'
    return f'<ol>{items}</ol>'


def article(locale, code, topic, guide, button, app_languages, zoom, icon, demo):
    ui = locale['ui']
    guides = locale['ble']['guides']
    copy = guides[topic]
    official = copy.get('official')
    _, number, keys, help_link = GUIDES[topic]
    faqs = copy.get('questions', []) + [locale['faq'][key] for key in keys]
    if topic == 'signal-strength':
        steps = (locale['faq']['rssi']['answer'], copy['tip'], ui['gaugeBody'])
    elif topic == 'device-not-showing':
        steps = (copy['tip'], locale['faq']['missing']['answer'], locale['faq']['earbuds']['answer'])
    elif topic in ('unnamed-device', 'free-scanner'):
        steps = (ui['scanBody'], copy['tip'], ui['saveBody'])
    elif topic in ('one-earbud', 'airpods-android', 'smartwatch'):
        steps = (copy['tip'], ui['scanBody'], guides['unnamed-device']['tip'])
    else:
        steps = (copy['tip'], ui['scanBody'], ui['gaugeBody'])
    def related(key):
        return f'<a class="watch" href="{guide}{key}/">{e(guides[key]["title"])} {icon("right")}</a>' if key else ''
    questions = ''.join(f'<h3>{text(q["question"])}</h3><p>{text(q["answer"])}</p>{related(q.get("topic"))}' for q in faqs)
    reference = ''
    if official:
        reference = f"""
<h2>{e(official['heading'])}</h2>
{numbered(official['steps'])}
<p class="ble-limit">{text(official['note'])}</p>
<div class="ble-links"><a class="watch" href="{FINDERS[topic]}">{e(official['open'])} {icon('out')}</a>
<a class="watch" href="{help_link[1]}">{e(official['source'])} {icon('out')}</a></div>"""
    elif help_link:
        source, href = help_link
        reference = f'<a class="watch" href="{href}"><bdi>{source}</bdi> {icon("out")}</a>'
    alt = copy['title'] if number == '02' else ui[{'01':'scan','03':'strong','04':'save'}[number]]
    screenshot = zoom('/apps/assets/'+shot(code,number), 'BLE Finder · '+alt)
    return f"""
<article class="ble-article{' ble-long' if official else ''}">
<div class="ble-reading">
<a class="ble-parent" href="{guide}">{e(ui["guide"])}</a>
<h1>{e(copy['title'])}</h1><p class="intro">{text(copy['lead'])}</p>{reference}
<h2>{e(copy['nearby'] if official else ui['how'])}</h2>
{numbered(steps)}
<p class="ble-limit">{e(ui['conditions'])}</p>
<div class="actions">{button}<a class="watch" data-ble-check hidden href="{guide}#check">{e(locale['ble']['check'])} {icon("right")}</a><noscript><a class="watch" href="{guide}#guide">{e(ui['guide'])}</a></noscript></div>
{app_languages}</div>
<figure>{screenshot}<figcaption>{e(ui['version'])}</figcaption></figure>
</article>
{demo() if topic == 'signal-strength' else ''}
<section class="faq ble-answers" id="answers"><h2>{e(ui['questions'])}</h2>{questions}</section>
"""
