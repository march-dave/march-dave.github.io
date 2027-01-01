"""Localized SOLWING 99 game directories, press coverage and short films."""
from html import escape as e

# Full versions on @ysangy, not the promotional Shorts.
FILMS = {
    'en': ('ARWC_6e5WeM', 'Your Star Brought Us Home'),
    'ko': ('VtiveCbwF9A', '이 별을 보고 돌아오세요'),
    'ja': ('essc2UJRVZA', '帰り道を照らす小さな星'),
    'zh-Hans': ('wSv-F1JWZ7M', '是你的星星带我们回家的'),
    'zh-Hant': ('edzOICnE_O0', '是妳的星星帶我們回家的'),
    'es': ('Muk00lh4RLs', 'Tu estrella nos trajo a casa'),
    'pt-BR': ('MOQYO9PEq5U', 'Sua estrela nos trouxe de volta'),
    'fr': ('w-eyeFWXoVY', 'Ton étoile nous a ramenés'),
    'de': ('vNMv9RGrWSQ', 'Dein Stern hat uns nach Hause geführt'),
    'it': ('Y9sg1vfhBJI', 'La tua stella ci ha riportati a casa'),
    'id': ('EEIzb_ck4f8', 'Bintangmu Menuntun Kami Pulang'),
    'tr': ('qZJa1ApyMMI', 'Yıldızın bize evin yolunu gösterdi'),
    'ru': ('srGQxo5iuvs', 'Твоя звезда привела нас домой'),
    'vi': ('YLkwoULe8aU', 'Ngôi sao nhỏ dẫn lối về nhà'),
    'pl': ('eL50c0qf0mc', 'Twoja gwiazdka wskazała nam drogę do domu'),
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
    duration = '<time datetime="PT4M37S" dir="ltr">4:37</time>'
    jump = f'<a class="film-jump" href="#film">{icon("play")}{watch} {duration}</a>'
    fallback = '<bdi lang="en">English</bdi>' if code != language else ''
    # Preserve the previously shared Polish URL. There is no Polish catalog locale.
    polish = ''
    if code == 'en':
        key, name = FILMS['pl']
        polish = f' data-pl-video="{key}" data-pl-title="{e(name)}"'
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
<img src="{folder}pilot.jpg" alt="{watch} · SOLWING 99" width="1280" height="720" loading="lazy" decoding="async">
<span class="film-play">{icon("play")}</span></a>
</div></section>"""
    return jump, panel


LINK_LABELS = {
    'en': ('Listed on', 'Featured in'),
    'ko': ('게임 디렉터리', '언론 보도'),
    'ja': ('ゲーム掲載サイト', 'メディア掲載'),
    'zh-Hans': ('游戏收录平台', '媒体报道'),
    'zh-Hant': ('遊戲收錄平台', '媒體報導'),
    'es': ('Directorios de juegos', 'En la prensa'),
    'pt-BR': ('Catálogos de jogos', 'Na imprensa'),
    'fr': ('Catalogues de jeux', 'Dans la presse'),
    'de': ('Spieleverzeichnisse', 'In der Presse'),
    'it': ('Cataloghi di giochi', 'Rassegna stampa'),
    'id': ('Direktori game', 'Liputan media'),
    'hi': ('गेम डायरेक्टरी', 'मीडिया कवरेज'),
    'ar': ('أدلة الألعاب', 'التغطية الإعلامية'),
    'tr': ('Oyun katalogları', 'Basında'),
    'ro': ('Cataloage de jocuri', 'În presă'),
    'hu': ('Játékkatalógusok', 'Sajtómegjelenések'),
    'ru': ('Каталоги игр', 'В прессе'),
    'th': ('แค็ตตาล็อกเกม', 'ข่าวจากสื่อ'),
    'vi': ('Danh mục trò chơi', 'Báo chí'),
    'fa': ('فهرست‌های بازی', 'بازتاب در رسانه‌ها'),
}


def press_link(item):
    caption = f'<small>{e(item["caption"])}</small>' if 'caption' in item else ''
    return (
        f'<a class="press-link" id="{e(item["id"])}" lang="{item.get("locale", "en")}" dir="ltr" '
        f'{"data-locale-only " if "locale" in item else ""}href="{e(item["url"])}" '
        f'target="_blank" rel="noopener noreferrer">{caption}<strong>{e(item["publisher"])}</strong></a>'
    )


def render_links(code, press):
    directory, coverage = map(e, LINK_LABELS[code])
    badges = """<a id="pixelpicked" lang="en" dir="ltr" href="https://pixelpicked.com/game/2Reeb3PPV72/solwing-99-space-shooter" target="_blank" rel="noopener noreferrer">
<img src="https://api.pixelpicked.com/api/badges/2Reeb3PPV72/live.png?theme=light" width="250" height="54" alt="SOLWING 99 on PixelPicked" referrerpolicy="no-referrer"></a>
<a id="projpilot" lang="en" dir="ltr" href="https://projpilot.com/games/solwing-99-space-shooter/" target="_blank" rel="noopener noreferrer">
<img src="https://projpilot.com/badge/solwing-99-space-shooter.svg?theme=light&amp;size=md" width="185" height="50" alt="Solwing 99: Space Shooter on ProjPilot" referrerpolicy="no-referrer"></a>
<a id="frontrow" lang="en" dir="ltr" href="https://frontrow.games/games/solwing-99-space-shooter/" target="_blank" rel="noopener noreferrer">
<img src="https://frontrow.games/badge/listed-light.png" width="200" height="56" alt="SOLWING 99 listed on Front Row" referrerpolicy="no-referrer"></a>
<a id="game-digger" lang="en" dir="ltr" href="https://thegamedigger.com/game/solwing-99-space-shooter" target="_blank" rel="noopener noreferrer">
<img src="https://thegamedigger.com/badge/featured-light.svg" width="209" height="56" alt="Featured on Game Digger" referrerpolicy="no-referrer"></a>"""
    # GameBus lists games for Korean players and has no badge picture: a name
    # link in the press style, on the Korean page only.
    listing = '' if code != 'ko' else """
<span class="press-links">
<a class="press-link" id="gamebus" lang="ko" dir="ltr" href="https://gamebus.app/new/solwing-99-space-shooter" target="_blank" rel="noopener noreferrer"><strong>게임버스</strong></a>
</span>"""
    visible = [item for item in press if item.get('locale', code) == code]
    pair = [item for item in visible if item['id'] in ('info-lux', 'info-gaming')]
    articles = '\n'.join(press_link(item) for item in visible if item not in pair)
    if pair:
        links = '\n'.join(press_link(item) for item in pair)
        articles += f'\n<span class="press-pair" role="group" aria-label="Article d’Info-Lux et son adaptation">{links}</span>'
    return f"""<div class="product-links">
<span class="directory-links" role="group" aria-labelledby="directory-title">
<span class="link-title" id="directory-title">{directory}</span>
<span class="directory-badges">
{badges}
</span>{listing}
</span>
<span class="press-links" role="group" aria-labelledby="coverage-title">
<span class="link-title" id="coverage-title">{coverage}</span>
{articles}
</span>
</div>"""
