"""Localized SOLWING 99 short film panel. Poster files use the film's language code."""
from html import escape as e

# Full versions on @ysangy, not the promotional Shorts.
FILMS = {
    'en': ('pIFWv5k-u3Q', 'Your Star Brought Us Home'),
    'ko': ('ClDIo2TRlmg', '이 별을 보고 돌아오세요'),
    'ja': ('DPfxKrJ52cc', '帰り道を照らす小さな星'),
    'zh-Hans': ('KKPEOYUGxmE', '是你的星星带我们回家的'),
    'zh-Hant': ('FLDE0AyA18Y', '是妳的星星帶我們回家的'),
    'es': ('LheCTwyjMGA', 'Tu estrella nos trajo a casa'),
    'pt-BR': ('Zm4cl9SeMXg', 'Sua estrela nos trouxe de volta'),
    'fr': ('-RyrT2lJej4', 'Ton étoile nous a ramenés'),
    'de': ('5yPAm0Co8dg', 'Dein Stern hat uns nach Hause geführt'),
    'it': ('JVvWP90pitY', 'La tua stella ci ha riportati a casa'),
    'id': ('K2Sq7sFt_pA', 'Bintangmu Menuntun Kami Pulang'),
    'tr': ('4kwCVrVvdiU', 'Yıldızın bize evin yolunu gösterdi'),
    'ru': ('gpFj6WDUbeI', 'Твоя звезда привела нас домой'),
    'vi': ('0aDV3ROf2h4', 'Ngôi sao nhỏ dẫn lối về nhà'),
    'pl': ('hxR7YrQgT6A', 'Twoja gwiazdka wskazała nam drogę do domu'),
}

# Watch link, audio selector and direct YouTube link in the page's language.
LABELS = {
    'en': ('Watch the short film', 'Audio language', 'Watch on YouTube'),
    'ko': ('단편 영화 보기', '음성 언어', 'YouTube에서 보기'),
    'ja': ('短編映画を観る', '音声言語', 'YouTube で観る'),
    'zh-Hans': ('观看短片', '音频语言', '在 YouTube 上观看'),
    'zh-Hant': ('觀看短片', '音訊語言', '在 YouTube 上觀看'),
    'es': ('Ver el cortometraje', 'Idioma del audio', 'Ver en YouTube'),
    'pt-BR': ('Assistir ao curta', 'Idioma do áudio', 'Assistir no YouTube'),
    'fr': ('Voir le court métrage', 'Langue audio', 'Voir sur YouTube'),
    'de': ('Kurzfilm ansehen', 'Audiosprache', 'Auf YouTube ansehen'),
    'it': ('Guarda il cortometraggio', 'Lingua audio', 'Guarda su YouTube'),
    'id': ('Tonton film pendek', 'Bahasa audio', 'Tonton di YouTube'),
    'hi': ('लघु फ़िल्म देखें', 'ऑडियो की भाषा', 'YouTube पर देखें'),
    'ar': ('شاهد الفيلم القصير', 'لغة الصوت', 'شاهد على YouTube'),
    'tr': ('Kısa filmi izle', 'Ses dili', 'YouTube’da izle'),
    'ro': ('Vezi scurtmetrajul', 'Limba audio', 'Vezi pe YouTube'),
    'hu': ('Kisfilm megtekintése', 'Hang nyelve', 'Megtekintés a YouTube-on'),
    'ru': ('Смотреть короткометражку', 'Язык озвучки', 'Смотреть на YouTube'),
    'th': ('ชมภาพยนตร์สั้น', 'ภาษาของเสียง', 'ชมบน YouTube'),
    'vi': ('Xem phim ngắn', 'Ngôn ngữ âm thanh', 'Xem trên YouTube'),
    'fa': ('تماشای فیلم کوتاه', 'زبان صدا', 'تماشا در YouTube'),
}


def render(code, asset, names, icon):
    watch, audio, youtube = map(e, LABELS[code])
    language = code if code in FILMS else 'en'
    video, title = FILMS[language]
    url = 'https://www.youtube.com/watch?v='
    folder = asset + 'solwing-99/'
    external = 'target="_blank" rel="noopener noreferrer"'
    duration = '<time datetime="PT4M49S" dir="ltr">4:49</time>'
    jump = f'<a class="film-jump" href="#film">{icon("play")}{watch} {duration}</a>'
    # These links also work when scripting is disabled.
    links = ''.join(
        f'<a lang="{lang}" data-title="{e(name)}" data-poster="{folder}{lang}.jpg" '
        f'href="{url}{key}" {external}>{e(names[lang])}</a>'
        for lang, (key, name) in FILMS.items()
    )
    panel = f"""
<section id="film" aria-labelledby="film-title">
<div class="film-info">
<p class="film-kicker">{watch} <span aria-hidden="true">·</span> {duration}</p>
<h2 id="film-title" lang="{language}" dir="auto" aria-live="polite">{e(title)}</h2>
<div id="film-label">{audio}</div>
<div class="film-options">{links}</div>
<a class="film-youtube" href="{url}{video}" {external}>{youtube} {icon("out")}</a>
</div>
<div class="film-screen">
<a class="film-poster" href="{url}{video}" {external} aria-labelledby="film-play film-title">
<span id="film-play" hidden>{watch}</span>
<img src="{folder}{language}.jpg" alt="" width="1280" height="720" loading="lazy" decoding="async">
<span class="film-play">{icon("play")}</span></a>
</div></section>"""
    return jump, panel
