"""Magnetometer overview, question pages and the sensor-free vector example."""
from html import escape as e

ANDROID = ('Android Developers', 'https://developer.android.com/develop/sensors-and-location/sensors/sensors_position')
SENSORS = ('Android Developers', 'https://developer.android.com/develop/sensors-and-location/sensors/sensors_overview')
COMPASS = ('Google Maps', 'https://support.google.com/maps/answer/2839911?co=GENIE.Platform%3DAndroid')
METALS = ('University of Michigan · PDF', 'https://em7e.eecs.umich.edu/pdf/ulaby_tables.pdf#page=23')
COIL = ('Minelab · PDF', 'https://www.minelab.com/media/wysiwyg/Downloads-global/articles/KBA_01-2_Basic_Metal_Detector_Operation.pdf')
# Screenshot index, background reading and two follow-up questions.
GUIDES = {
    'sensor-check': (3, SENSORS, ('demo-mode','not-working')),
    'metal-detection': (1, METALS, ('gold-detection','magnetometer-vs-metal-detector')),
    'microtesla': (2, ANDROID, ('compass-calibration','metal-detection')),
    'compass-calibration': (0, COMPASS, ('microtesla','not-working')),
    'not-working': (1, SENSORS, ('sensor-check','compass-calibration')),
    'gold-detection': (1, METALS, ('metal-detection','magnetometer-vs-metal-detector')),
    'magnetometer-vs-metal-detector': (0, COIL, ('metal-detection','microtesla')),
    'demo-mode': (0, SENSORS, ('sensor-check','microtesla')),
}


def example(m):
    # Two vectors of equal length. Their chord gives the change from baseline.
    return f"""
<section class="mag-model" id="example" hidden>
<div><h2>{e(m['example'])}</h2><p>{e(m['model'])}</p>
<div class="mag-angle"><label for="angle">{e(m['angle'])}</label><output dir="ltr" id="degrees" for="angle">60°</output></div>
<input dir="ltr" id="angle" type="range" min="0" max="180" step="1" value="60">
<div class="mag-scale" dir="ltr"><span>0°</span><span>90°</span><span>180°</span></div></div>
<div class="mag-plot">
<svg viewBox="0 0 300 164" aria-hidden="true" fill="none" stroke-width="2">
<g stroke="#415976"><path d="M20 144a130 130 0 0 1 260 0M85 144a65 65 0 0 1 130 0M150 14v130" stroke-dasharray="4 5"/>
<path d="M16 144h268"/></g>
<path stroke="#97baff" stroke-width="4" d="M150 144H280"/>
<line id="vector" stroke="#fff" stroke-width="4" x1="150" y1="144" x2="215" y2="31.42"/>
<line id="change" stroke="#68f2c5" stroke-width="4" x1="280" y1="144" x2="215" y2="31.42"/>
<circle fill="#fff" cx="150" cy="144" r="5"/><circle fill="#68f2c5" cx="280" cy="144" r="5"/>
<circle fill="#68f2c5" id="end" cx="215" cy="31.42" r="5"/></svg>
<div class="mag-result"><span id="change-label">{e(m['delta'])}</span> <output id="difference" aria-labelledby="change-label" dir="ltr" for="angle">50 µT</output></div>
</div></section>"""


def overview(locale, home, icon):
    # Features, steps and common questions for the languages that have these texts.
    m, ui = locale['magnetometer'], locale['ui']
    if 'overview' not in m:
        return ''
    copy = m['overview']
    def rows(key):
        return ''.join(f'<li>{e(row)}</li>' for row in copy[key])
    def related(key):
        return f'<a class="watch" href="{home}{key}/">{e(m["guides"][key]["title"])} {icon("right")}</a>' if key else ''
    questions = ''.join(f'<div><h3>{e(q["question"])}</h3><p>{e(q["answer"])}</p>{related(q.get("topic"))}</div>'
                        for q in copy['questions'])
    return f"""
<section class="mag-use">
<div><h2>{e(copy['shows'])}</h2><ul>{rows('points')}</ul></div>
<div><h2>{e(copy['use'])}</h2><ol>{rows('steps')}</ol></div>
</section>
<section class="mag-next" id="faq"><h2>{e(ui['questions'])}</h2><div>{questions}</div></section>"""


def render(locale, topic, home, images, badge, button, languages, zoom, icon):
    m, ui = locale['magnetometer'], locale['ui']
    items = m['guides']
    def shot(index):
        label = m[('dial','history','details','sensor')[index]]
        return zoom('/apps/assets/'+images[index], 'Magnetometer · '+label)
    def question(key):
        return (f'<a class="mag-link" href="{home}{key}/" data-mag-topic="{key}">'
                f'<span>{e(items[key]["title"])}</span>{icon("right")}</a>')
    caption = f'<figcaption>{e(m["caption"])}</figcaption>'
    featured = GUIDES[topic][2] if topic else ()
    topics = ''.join(question(key) for key in GUIDES if key != topic and key not in featured)
    index = f'<section class="mag-index" id="topics"><h2>{e(m["topics"])}</h2><div>{topics}</div></section>'
    if not topic:
        return f"""
<section class="mag-hero">
<div><div class="app-label">{badge}<bdi>Magnetometer</bdi></div>
<h1>{e(m['headline'])}</h1><p>{e(m['intro'])}</p>
<div class="actions">{button}<a href="#topics" class="btn sub">{e(m['topics'])} ↓</a></div>
{languages}</div>
<figure><div class="mag-gallery">{shot(0)}{shot(1)}{shot(2)}</div>{caption}</figure>
</section>{overview(locale, home, icon)}{index}{example(m)}"""
    item = items[topic]
    number, (source, href), related = GUIDES[topic]
    notes = ''.join(f'<li>{e(point)}</li>' for point in item['points'])
    other = ''.join(f'<div>{question(key)}<p>{e(items[key]["lead"])}</p></div>' for key in related)
    return f"""
<article class="mag-article">
<div class="mag-reading">
<div><a class="app-label" href="{home}">{badge}<bdi>Magnetometer</bdi></a>
<h1>{e(item['title'])}</h1><p class="mag-lead">{e(item['lead'])}</p>
<h2>{e(m['notes'])}</h2><ul>{notes}</ul>
<div class="actions">{button}<a class="watch" href="{e(href)}"><bdi>{source}</bdi>{icon('out')}</a></div>
{languages}</div><figure>{shot(number)}{caption}</figure>
</div>
{example(m) if topic in ('microtesla','compass-calibration','not-working') else ''}
<section class="mag-next"><h2>{e(ui['questions'])}</h2><div>{other}</div></section>
</article>{index}"""
