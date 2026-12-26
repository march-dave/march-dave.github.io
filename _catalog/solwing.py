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

# Film shortcut and direct YouTube link in the page language.
LABELS = {
    'en': ('Watch the short film', 'Watch on YouTube'),
    'ko': ('단편 영화 보기', 'YouTube에서 보기'),
    'ja': ('短編映画を観る', 'YouTube で観る'),
    'zh-Hans': ('观看短片', '在 YouTube 上观看'),
    'zh-Hant': ('觀看短片', '在 YouTube 上觀看'),
    'es': ('Ver el cortometraje', 'Ver en YouTube'),
    'pt-BR': ('Assistir ao curta', 'Assistir no YouTube'),
    'fr': ('Voir le court métrage', 'Voir sur YouTube'),
    'de': ('Kurzfilm ansehen', 'Auf YouTube ansehen'),
    'it': ('Guarda il cortometraggio', 'Guarda su YouTube'),
    'id': ('Tonton film pendek', 'Tonton di YouTube'),
    'hi': ('लघु फ़िल्म देखें', 'YouTube पर देखें'),
    'ar': ('شاهد الفيلم القصير', 'شاهد على YouTube'),
    'tr': ('Kısa filmi izle', 'YouTube’da izle'),
    'ro': ('Vezi scurtmetrajul', 'Vezi pe YouTube'),
    'hu': ('Kisfilm megtekintése', 'Megtekintés a YouTube-on'),
    'ru': ('Смотреть короткометражку', 'Смотреть на YouTube'),
    'th': ('ชมภาพยนตร์สั้น', 'ชมบน YouTube'),
    'vi': ('Xem phim ngắn', 'Xem trên YouTube'),
    'fa': ('تماشای فیلم کوتاه', 'تماشا در YouTube'),
}


def render(code, asset, icon):
    watch, youtube = map(e, LABELS[code])
    language = code if code in FILMS else 'en'
    video, title = FILMS[language]
    url = 'https://www.youtube.com/watch?v=' + video
    folder = asset + 'solwing-99/'
    external = 'target="_blank" rel="noopener noreferrer"'
    duration = '<time datetime="PT4M49S" dir="ltr">4:49</time>'
    jump = f'<a class="film-jump" href="#film">{icon("play")}{watch} {duration}</a>'
    fallback = '<bdi lang="en">English</bdi>' if code != language else ''
    # Preserve the previously shared Polish URL. There is no Polish catalog locale.
    polish = ''
    if code == 'en':
        key, name = FILMS['pl']
        polish = f' data-pl-video="{key}" data-pl-title="{e(name)}" data-pl-poster="{folder}pl.jpg"'
    panel = f"""
<section id="film" aria-labelledby="film-title"{polish}>
<div class="film-info">
<h2 id="film-title" lang="{language}" dir="auto">{e(title)}</h2>
<div class="film-meta">{duration}{fallback}
<a class="film-youtube" href="{url}" {external}>{youtube} {icon("out")}</a></div>
</div>
<div class="film-screen">
<a class="film-poster" href="{url}" {external} aria-labelledby="film-play film-title">
<span id="film-play" hidden>{watch}</span>
<img src="{folder}{language}.jpg" alt="" width="1280" height="720" loading="lazy" decoding="async">
<span class="film-play">{icon("play")}</span></a>
</div></section>"""
    return jump, panel
