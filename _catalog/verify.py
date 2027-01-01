"""Verify offline navigation, metadata, language, UTM tags and deployment settings."""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import ble
import magnetometer
import skreela
import solwing
from html import escape
from urllib.parse import parse_qs, urlsplit
import xml.etree.ElementTree as xml
root=Path(__file__).resolve().parent
site=root.parent
apps={a['slug']:a for a in json.loads((root/'apps.json').read_text())}
class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.faq={}
        self.faq_id=None
        self.faq_field=None
        self.ids=set()
        self.links=[]
        self.ld=[]
        self.tags=[]
        self.schema=False
    def handle_starttag(self, name, attrs):
        d=dict(attrs)
        self.tags.append((name,d))
        if name=='details' and 'id' in d:
            self.faq_id=d['id']
            self.faq[self.faq_id]={}
        if self.faq_id and name in ('summary','p'):
            self.faq_field=name
            self.faq[self.faq_id][name]=''
        if 'id' in d:
            assert d['id'] not in self.ids
            self.ids.add(d['id'])
        for field in ('src','href'):
            if field in d:self.links.append(d[field])
        if name=='img':
            assert (d.get('src') or '').strip(),('Image without a source',d)
            assert (d.get('alt') or '').strip(),('Missing or empty image alt',d['src'])
        self.schema=d.get('type')=='application/ld+json'
    def handle_data(self,d):
        if self.schema:self.ld.append(json.loads(d))
        if self.faq_field:self.faq[self.faq_id][self.faq_field]+=d
    def handle_endtag(self,name):
        if name=='script':self.schema=False
        if name=='details':self.faq_id=None
        if name==self.faq_field:self.faq_field=None
domain='https://march-dave.github.io'
names=json.loads((root/'languages.json').read_text())
languages={('' if k=='en' else k.lower()):k for k in names}
translations={code:json.loads((root/'locales'/f'{code}.json').read_text()) for code in names}
order=json.loads((root/'order.json').read_text())
anchors=order['faq']
search=json.loads((root/'search.json').read_text())
assert set(search)==set(translations)
for code,words in search.items():
    assert set(words)=={'all',*order['apps']},code
    for key,entries in words.items():
        assert len(entries)>(4 if key!='all' else 1) and len({entry.lower() for entry in entries})==len(entries),(code,key)
        assert all(entry and entry==entry.strip() and ',' not in entry for entry in entries),(code,key)
for code,copy in translations.items():
    taglines=[a['tagline'] for a in copy['apps'].values() if 'tagline' in a]
    assert len(set(taglines))==len(taglines),code
    assert not [t for t in taglines if t!=t.strip() or t[-1:] in '.。।' or ' · ' in t],code
assert len(anchors)==16
def check_faq(doc,code):
    assert list(doc.faq)==anchors,code
    for key in anchors:
        original=translations[code]['faq'][key]
        q,a=doc.faq[key]['summary'],doc.faq[key]['p']
        assert (q,a)==(original['question'],original['answer']),(code,key)
        punctuation=('?', '？', '؟')
        assert q.endswith(punctuation) and a and not a.endswith(punctuation),(code,key,q)
        for text in (q,a):
            for pattern,language in [('[가-힣]','ko'),('[ぁ-んァ-ン]','ja'),('[ऀ-ॿ]','hi'),('[ก-๙]','th'),('[А-Яа-я]','ru')]:
                assert bool(re.search(pattern,text))==(code==language),(code,key,text)
            assert bool(re.search('[ء-ي]',text))==(code in ('ar','fa')),(code,key,text)
            if code.startswith('zh-'): assert re.search('[一-鿿]',text)
        assert q.startswith('¿')==(code=='es'),(code,key,q)
        assert len({loc['faq'][key]['answer'] for loc in translations.values()})==len(names),key
def check_questions(questions,topics,text,render,f):
    assert questions and len({q['question'] for q in questions})==len(questions),f
    for q in questions:
        assert set(q)-{'topic','link'}=={'question','answer'} and q['question'].endswith(('?', '？', '؟')),(f,q)
        assert q['answer'].strip() and not q['answer'].endswith(('?', '？', '؟')),(f,q)
        assert f"<h3>{render(q['question'])}</h3><p>{render(q['answer'])}</p>" in text,(f,q)
        if 'topic' in q:
            # The list of all guides links there too, so look right after the answer.
            after=text.split(f"<p>{render(q['answer'])}</p>",1)[1]
            assert q['topic'] in topics and re.match(rf'<a class="watch" href="/apps/[^"]*/{q["topic"]}/">',after),(f,q)
        if 'link' in q:
            label,address=q['link']['label'],q['link']['url']
            assert set(q['link'])=={'label','url'} and label.strip() and urlsplit(address).scheme=='https',(f,q)
            assert f'<p>{render(q["answer"])}</p><a class="watch" href="{escape(address)}">{escape(label)} ' in text,(f,q)
analytics=(root/'analytics.html').read_text()
verification=(root/'site-tags.html').read_text()
policies={}
for slug,app in apps.items():
    if 'privacyLanguages' in app:
        policies[slug]={code:'/apps/'+(key+'/' if key else '')+slug+'/privacy/'
                        for key,code in languages.items() if code in app['privacyLanguages']}
        assert set(policies[slug])==set(app['privacyLanguages'])
        assert policies[slug]['en']==app['privacy']
text_link_urls={(code,slug,link['id']):link['url'] for code,loc in translations.items()
                for slug,app in loc['apps'].items() for link in app.get('textLinks', [])}
assert text_link_urls=={
    ('en','skreela','accessible-android'):'https://accessibleandroid.com/app/skreela-floating-screenshot/',
    ('en','skreela','top-tech-tidbits'):'https://toptechtidbits.com/directories/app-directory/#skreela-floating-screenshot',
    ('ja','ble-finder','suzaku-manga'):'https://suzaku.or.jp/suzaku-studio/archives/79567',
    ('ja','ble-finder','suzaku'):'https://suzaku.or.jp/suzaku-studio/archives/79280',
    ('ja','skreela','tamago'):'https://tamago.atombase.app/product/skreela--my2faml1',
    ('ja','skreela','yurukeizai'):'https://yurukeizai.tetodo.jp/articles/pr-a2j4z4m334x5b1f/',
    ('ja','skreela','suzaku'):'https://suzaku.or.jp/suzaku-studio/archives/79431',
}
assert {slug:app['getIndieApps'] for slug,app in apps.items() if 'getIndieApps' in app}=={
    'ble-finder':'ble-finder-bluetooth-scanner',
}
app_navi={slug:app['appNavi'] for slug,app in apps.items() if 'appNavi' in app}
assert app_navi=={
    'ble-finder':'ble-finder-bluetooth-scanner',
    'skreela':'skreela-floating-screenshot',
    'tunowave-radio':'tunowave-radio',
}
assert set(policies['tunowave-radio'])=={'en','it','ko'}
assert set(policies['spectrum-meter'])=={'en','ja','ko'}
pages={}
for f in [*site.glob('index.html'),*site.glob('*/index.html'),*(site/'apps').glob('*/index.html'),*(site/'apps').glob('*/*/index.html'),*(site/'apps').glob('*/*/*/index.html')]:
    if f.parent.name=='sumfall':continue
    text=f.read_text()
    # Privacy pages are script-free. Only home pages carry the Search Console tag.
    assert text.count(analytics)==int(f.parent.name!='privacy') and (verification in text)==(f.relative_to(site).parts[0]!='apps'),f
    doc=Audit()
    doc.feed(text)
    pages[f]=doc
assert len(pages)==len(languages)*(len(apps)+2+len(ble.GUIDES)+len(magnetometer.GUIDES)+len(skreela.GUIDES))+sum(map(len,policies.values())),len(pages)
expected={domain+'/sumfall/'}
for f,p in pages.items():
    parts=list(f.relative_to(site).parts[:-1])
    catalog=bool(parts and parts[0]=='apps')
    if catalog:parts.pop(0)
    locale=parts.pop(0) if parts and parts[0] in languages else ''
    code=languages[locale]
    slug=parts[0] if parts else ''
    topic=parts[1] if len(parts)>1 else None
    route='/'.join(parts)
    tags=[k for k,_ in p.tags]
    # site.js styles a select only inside .select-field and finds its label through "for".
    selects=[d for k,d in p.tags if k=='select']
    assert len(selects)==sum('select-field' in d.get('class','').split() for _,d in p.tags),f
    assert all(sum(k=='label' and l.get('for')==d['id'] for k,l in p.tags)==1 for d in selects),f
    canonical=domain+'/'+f.relative_to(site).as_posix().removesuffix('index.html')
    expected.add(canonical)
    assert [d['href'] for k,d in p.tags if d.get('rel')=='canonical']==[canonical]
    alts={d['hreflang']:d['href'] for k,d in p.tags if d.get('rel')=='alternate'}
    play=[]
    for raw in p.links:
        u=urlsplit(raw)
        if u.scheme:
            assert u.scheme in ('tel','https') or (topic=='privacy' and u.scheme=='mailto'),(f,raw)
            if u.netloc=='play.google.com' and u.path.endswith('/details'):
                play.append(parse_qs(u.query))
            if u.netloc!='march-dave.github.io':continue
        if u.path.startswith('/'): dest=site/u.path.lstrip('/')
        else:dest=(f.parent/u.path).resolve() if u.path else f
        if dest.is_dir():dest=dest/'index.html'
        assert dest.is_relative_to(site) and dest.is_file(),(f,dest)
        if u.fragment:assert u.fragment in pages[dest].ids,(f,raw)
    trackers=[d for k,d in p.tags if k=='script' and d.get('src')=='/apps/assets/ai-referrals.js']
    assert len(trackers)==int(topic!='privacy'),f
    if trackers:
        tracker=trackers[0]
        assert 'defer' in tracker,f
        if catalog:
            target=apps[slug or 'ble-finder']
            assert tracker['data-app']==target['slug'] and tracker['data-package-id']==target['id'],f
            assert tracker['data-page']==(topic or ('overview' if slug else 'catalog')),f
        else:
            assert tracker['data-page']=='home' and 'data-app' not in tracker and 'data-package-id' not in tracker,f
        scripts=[d['src'] for k,d in p.tags if k=='script' and 'defer' in d]
        assert scripts[0]==tracker['src'],f
    coverage=[d for k,d in p.tags if k=='a' and d.get('class')=='press-link' and d.get('id')!='gamebus']
    gamebus='https://gamebus.app/new/solwing-99-space-shooter'
    assert p.links.count(gamebus)==int(slug=='solwing-99' and not topic and code=='ko'),f
    press=[item for item in apps.get(slug,{}).get('press',[]) if item.get('locale',code)==code] if not topic else []
    assert len(coverage)==len(press),f
    assert p.links.count('/apps/assets/press.css?v=5')==int(bool(press)),f
    if slug=='solwing-99' and not topic:
        expected_press=[
            {'id':'astig','publisher':'ASTIG','url':'https://astig.ph/solwing-99-space-shooter-android-indie-game-philippines-2026/'},
            {'id':'kongmng','publisher':'KongMNG Game Wire','url':'https://kongmnggamewire.com/articles/solwing-99-android-2003-remake-free-offline/'}
        ]
        multianime={'id':'multianime','publisher':'MultiAnime','locale':code,'url':'https://multianime.com.mx/2026/12/30/solwing-99-juego-naves-gratis-android-ia/'}
        if code=='vi':
            expected_press[0:0]=[
                {'id':'game2t','publisher':'Game2T','locale':'vi','url':'https://game2t.com/solwing-99-dua-game-ban-tau-c-nam-2003-len-android-voi-long-tieng-viet-mien-phi/'},
                {'id':'tek2t','publisher':'Tek2T','locale':'vi','url':'https://tek2t.com/solwing-99-hoi-sinh-tro-choi-c-nam-2003-len-android-bang-quy-trinh-phat-trien-ai/'}
            ]
        if code=='zh-Hant':
            expected_press.insert(0,{'id':'gamenewsdaily','publisher':'GameNewsDaily','locale':'zh-Hant','url':'https://gamenewsdaily.net/solwing-99-android-free-shooter-2003-remake/'})
        if code=='pt-BR':
            expected_press.insert(0,{'id':'jwave','publisher':'JWave','locale':'pt-BR','url':'https://www.jwave.com.br/2026/12/solwing-99-jogo-de-nave-criado-em-2003-para-o-prompt-do-windows-ganha-versao-para-android-com-ajuda-de-ia/'})
        if code=='es':
            expected_press.insert(0,multianime)
        if code=='en':
            expected_press.insert(0,multianime)
            expected_press.insert(1,{'id': 'techplugged', 'publisher': 'TechPlugged', 'locale': 'en', 'url': 'https://techplugged.com/solwing-99-2003-command-prompt-game-android/'})
            expected_press.append({'id': 'pinoy-gaming', 'publisher': 'Pinoy Gaming Network', 'locale': 'en', 'url': 'https://www.pinoygaming.net/solwing-99-space-shooter-android-offline/'})
        if code in ('es','en'):
            expected_press.insert(1,{'id':'onedigital','publisher':'OneDigital','locale':code,'url':'https://onedigital.mx/2026/12/27/revision-solwing-99-shooter-android/'})
        if code=='de':
            expected_press.insert(0,{'id':'gamersat','publisher':'Gamers.at','locale':'de','url':'https://www.gamers.at/indie-roundup-week-53-skipisten-koop-chaos-neue-demos/#:~:text=SOLWING%2099'})
        if code=='en':
            expected_press.insert([item['id'] for item in expected_press].index('astig'),{'id':'gamersat','publisher':'Gamers.at','locale':'en','url':'https://www.gamers.at/indie-roundup-week-53-skipisten-koop-chaos-neue-demos/#:~:text=SOLWING%2099'})
        if code=='ja':
            expected_press.append({'id':'madonomori','publisher':'窓の杜','locale':'ja','url':'https://forest.watch.impress.co.jp/docs/digest/2168653.html#:~:text=Solwing%2099'})
        if code=='fr':
            expected_press.extend([
                {'id': 'info-lux', 'publisher': 'Info-Lux', 'locale': 'fr', 'caption': 'Article original', 'url': 'https://www.info-lux.com/gaming-jeu-mobile-solwing-99-il-ressuscite-son-jeu-video-23-ans-plus-tard-grace-a-lia/actualites/'},
                {'id': 'info-gaming', 'publisher': 'Info-Gaming.fr', 'locale': 'fr', 'caption': 'Adaptation', 'url': 'https://www.info-gaming.fr/solwing-99-shoot-em-up-android-gratuit-sans-pub-hors-ligne-10-boss-15-langues.html'}
            ])
        assert press==expected_press,f
    if slug=='spectrum-meter' and not topic:
        assert press==[{'id':'hortidaily','publisher':'HortiDaily','url':'https://www.hortidaily.com/article/9903816/a-first-look-at-light-uniformity-across-the-bench/'}],f
    if press:
        content=f.read_text()
        row=content.split('<div class="product-links">',1)[1].split('</div>',1)[0]
        for link,item in zip(coverage,press,strict=True):
            assert link['href']==item['url'] and p.links.count(item['url'])==1,f
            assert link['id']==item['id'] and link['lang']==item.get('locale','en') and link['dir']=='ltr',f
            assert ('data-locale-only' in link)==('locale' in item),f
            assert link['target']=='_blank' and set(link['rel'].split())=={'noopener','noreferrer'},f
            prefix='' if slug=='solwing-99' else '<span>Featured in</span> '
            if 'caption' in item:
                prefix=f"<small>{item['caption']}</small>"
            assert f"{prefix}<strong>{item['publisher']}</strong></a>" in row,f
        if slug=='solwing-99':
            expected_links=[
                'https://pixelpicked.com/game/2Reeb3PPV72/solwing-99-space-shooter',
                'https://projpilot.com/games/solwing-99-space-shooter/',
                'https://frontrow.games/games/solwing-99-space-shooter/',
                'https://thegamedigger.com/game/solwing-99-space-shooter'
            ]
            if code=='ko':
                expected_links.append(gamebus)
        else:
            assert '<cite' not in content and '<time' not in content,f
            expected_links=['https://www.producthunt.com/posts/spectrum-meter']
        expected_links.extend(item['url'] for item in press)
        if slug=='spectrum-meter' and code=='en':
            expected_links.append('https://fazier.com')
        if slug=='spectrum-meter' and code=='ja':
            expected_links.append('https://www.ideavalu.com/p/spectrum-meter')
        assert re.findall(r'<a [^>]*href="([^"]+)"',row)==expected_links,f
    appnavi=[d for k,d in p.tags if k in ('a','img') and 'appnavi.dev' in d.get('href',d.get('src',''))]
    assert len(appnavi)==2*int(slug in app_navi and not topic),f
    if appnavi:
        link,badge=appnavi
        lang=code if code in ('ko','ja','es','de','hi','ar') else 'en'
        if code in ('zh-Hans','zh-Hant'): lang='zh'
        assert link['id']=='appnavi' and link['lang']==lang,f
        assert link['href']==f'https://appnavi.dev/{lang}/apps/{app_navi[slug]}/',f
        assert link['target']=='_blank' and {'noopener','noreferrer'}<=set(link['rel'].split()),f
        assert badge['src']==f'https://appnavi.dev/badge/{lang}-light.svg' and badge['referrerpolicy']=='no-referrer',f
        assert 'APP NAVI' in badge['alt'] and apps[slug]['title'] in badge['alt'],f
        assert badge['width']==('236' if lang=='de' else '190') and badge['height']=='44',f
    if topic=='privacy':
        urls=policies[slug]
        assert canonical==domain+urls[code] and 'script' not in tags,f
        assert ('html',{'lang':code}) in p.tags and tags.count('h1')==tags.count('title')==1,f
        assert alts=={lc:domain+path for lc,path in {**urls,'x-default':urls['en']}.items()},f
        assert {d['hreflang']:d['href'] for k,d in p.tags if k=='a' and 'hreflang' in d}==urls,f
        assert urls[code].removesuffix('privacy/') in p.links,f
        text=f.read_text()
        assert apps[slug]['id'] in text and f"<h1>{translations[code]['ui']['privacy']}</h1>" in text,f
        assert (root/'privacy'/slug/f'{code}.html').read_text().strip() in text,f
        assert any(link.startswith('mailto:') for link in p.links),f
        continue
    assert len(parts)<=2 and (not topic or (slug=='ble-finder' and topic in ble.GUIDES)
                              or (slug=='magnetometer' and topic in magnetometer.GUIDES)
                              or (slug=='skreela' and topic in skreela.GUIDES)),f
    for resource in ('guide.js','guide.css'):
        assert p.links.count('/apps/assets/skreela/'+resource)==int(slug=='skreela'),f
    if slug=='skreela':
        text=f.read_text()
        data=skreela.read(code)
        copy=data['guides'][topic] if topic else data
        links=[d['data-skreela-topic'] for k,d in p.tags if 'data-skreela-topic' in d]
        assert set(links)==set(skreela.GUIDES)-{topic} and len(links)==len(set(links)),f
        assert set(data['guides'])==set(skreela.GUIDES) and 'topics' in p.ids,f
        assert p.ld[0]['description']==data['lead'] and escape(data['caption']) in text,f
        assert p.ld[0]['screenshot']==[domain+'/apps/assets/'+i for i in skreela.screens(topic)],f
        assert all(guide['alt'].strip() for guide in data['guides'].values()),f
        assert all(urlsplit(i).path in p.links for i in p.ld[0]['screenshot']),f
        assert '<h1>'+escape(copy['title'])+'</h1>' in text,f
        assert [d['content'] for k,d in p.tags if d.get('name')=='description']==[copy['lead']],f
        if topic:
            app,article,crumbs=p.ld
            assert article['@type']=='Article' and article['url']==canonical and article['inLanguage']==code,f
            assert article['headline']==copy['title'] and article['description']==copy['lead'],f
            assert article['image']==app['screenshot'][0] and article['author']==app['author'],f
            assert crumbs['@type']=='BreadcrumbList' and crumbs['itemListElement'][-1]['item']==canonical,f
            assert len(copy['steps'])>=3 and all(s.strip() and escape(s) in text for s in copy['steps']),f
            assert code=='en' or copy['title']!=skreela.read('en')['guides'][topic]['title'],f
    for resource in ('guide.js','guide.css'):
        assert p.links.count('/apps/assets/magnetometer/'+resource)==int(slug=='magnetometer'),f
    if slug=='magnetometer':
        m=translations[code]['magnetometer']
        guide=m['guides']
        text=f.read_text()
        links=[d['data-mag-topic'] for k,d in p.tags if 'data-mag-topic' in d]
        assert set(links)==set(magnetometer.GUIDES)-{topic} and len(links)==len(set(links)),f
        assert all(v.strip() for k,v in m.items() if k not in ('guides','overview')),code
        more=None if topic else m.get('overview')
        assert ('faq' in p.ids)==('class="mag-use"' in text)==bool(more),f
        if more:
            assert set(more)=={'searchTitle','shows','points','use','steps','questions'},f
            rows=[more['shows'],*more['points'],more['use'],*more['steps']]
            assert all(row.strip() and escape(row) in text for row in rows) and len(set(rows))==len(rows),f
            check_questions(more['questions'],magnetometer.GUIDES,text,escape,f)
        if not topic:
            page_title=more['searchTitle'] if more else 'Magnetometer | '+m['headline']
            assert f'<title>{escape(page_title)}</title>' in text,f
            assert f"<h1>{escape(m['headline'])}</h1><p>{escape(m['intro'])}</p>" in text,f
        assert 'topics' in p.ids and escape(m['caption']) in text,f
        model=topic in (None,'microtesla','compass-calibration','not-working')
        assert ('angle' in p.ids)==('example' in p.ids)==model,f
        assert p.ld[0]['description']==m['intro'],f
        assert not any('/mosquito-detect-compass/' in u for u in p.links),f
        lc=code.lower() if code in apps[slug]['languages'] else 'en'
        base=domain+'/apps/assets/'
        folder='' if lc=='en' else lc+'/'
        images=[base+'shots/'+folder+f'magnetometer-{n}.webp' for n in range(1,4)]
        title,description=m['headline'],m['intro']
        if topic:
            entry=guide[topic]
            title,description=entry['title'],entry['lead']
            assert len(entry['points'])==2 and len(set(entry['points']))==2,f
            fields=[title,description,*entry['points']]
            assert all(val.strip() and escape(val) in text for val in fields),f
            if code!='en':
                other=translations['en'][slug]['guides'][topic]
                assert not set(fields).intersection([other['title'],other['lead'],*other['points']]),f
            idx,source,related=magnetometer.GUIDES[topic]
            images.append(base+f'magnetometer/{lc}-sensor.webp')
            images=[images[idx]]
            assert source[1] in p.links and set(related)<=set(links),f
            app,article,crumbs=p.ld
            assert article['@type']=='Article' and article['url']==canonical and article['inLanguage']==code,f
            assert article['headline']==title and article['description']==description,f
            assert article['image']==images[0] and article['about']['name']==app['name'],f
            assert crumbs['@type']=='BreadcrumbList' and crumbs['itemListElement'][-1]['item']==canonical,f
        assert p.ld[0]['screenshot']==images and all(urlsplit(i).path in p.links for i in images),f
        assert '<h1>'+escape(title)+'</h1>' in text,f
        assert [d['content'] for k,d in p.tags if d.get('name')=='description']==[description],f
    ble_assets='/apps/assets/ble-finder/'
    assert p.links.count(ble_assets+'referrals.js?v=2')==int(catalog and slug in ('','ble-finder')),f
    guide_version = 3 if code == 'ja' and not topic else 2
    for resource in ('guide.css?v=4',f'guide.js?v={guide_version}'):
        assert p.links.count(ble_assets+resource)==int(slug=='ble-finder'),f
    ble_locale = code if code in apps['ble-finder']['languages'] else 'en'
    if catalog and not slug:
        assert ble_assets+f'{ble_locale.lower()}-123-03.webp' in p.links,f
    if slug=='ble-finder':
        strings=translations[code]['ble']
        assert set(strings)==set(translations['en']['ble']),code
        assert set(strings['guides'])==set(ble.GUIDES),code
        assert all(v.strip() for k,v in strings.items() if k!='guides'),code
        assert set(d['data-topic'] for k,d in p.tags if 'data-topic' in d)==set(ble.GUIDES)-{topic},f
        assert ('check' in p.ids)==(not topic),f
        assert all(old not in f.read_text() for old in ('1.1.4','1.2.1','-121-')),f
        assert '1.2.3' in translations[code]['ui']['version'] and escape(translations[code]['ui']['version']) in f.read_text(),f
        expected_links = [urlsplit(alts[lc]).path for lc in apps[slug]['languages'] if lc!=code]
        assert [d['href'] for k,d in p.tags if k=='a' and d.get('class')=='ble-language']==expected_links,f
        screen_ids = [ble.GUIDES[topic][1]] if topic else ['03','01','03','04']
        sources = [d['src'] for k,d in p.tags if k=='img' and d.get('src','').startswith(ble_assets)]
        assert sources==[ble_assets+f'{ble_locale.lower()}-123-{n}.webp' for n in screen_ids],f
        if topic:
            content=strings['guides'][topic]
            assert all(content[key].strip() for key in ('title','lead','tip')),f
            for key,value in content.items():
                if code!='en':
                    assert value!=translations['en']['ble']['guides'][topic].get(key),(code,topic,key)
            text=f.read_text()
            page_title=content.get('searchTitle',content['title'])+' | BLE Finder'
            assert f'<title>{escape(page_title)}</title>' in text,f
            assert f"<h1>{escape(content['title'])}</h1><p class=\"intro\">{ble.text(content['lead'])}</p>" in text,f
            assert ble.numbered([content['tip']])[4:-5] in text,f
            for key in ble.GUIDES[topic][2]:
                q=translations[code]['faq'][key]
                assert f"<h3>{ble.text(q['question'])}</h3><p>{ble.text(q['answer'])}</p>" in text,(f,key)
            # A guide can open with the maker's own steps and add its own questions.
            more=set(content)-{'title','searchTitle','lead','tip'}
            assert more in (set(),{'official','nearby','questions'}),f
            assert ('ble-long' in text)==bool(more),f
            if more:
                official=content['official']
                assert ble.numbered(official['steps']) in text,f
                assert ble.numbered([translations[code]['ui']['scanBody']])[4:-5] in text,f
                rows=[official['heading'],*official['steps'],official['note'],content['nearby']]
                assert all(row.strip() and ble.text(row) in text for row in rows) and len(set(rows))==len(rows),f
                for label,address in ((official['open'],ble.FINDERS[topic]),(official['source'],ble.GUIDES[topic][3][1])):
                    assert f'<a class="watch" href="{address}">{escape(label)} ' in text,f
                check_questions(content['questions'],ble.GUIDES,text,ble.text,f)
            assert p.ld[1]['@type']=='Article' and p.ld[1]['description']==content['lead'],f
            assert p.ld[1]['headline']==content['title'] and p.ld[1]['inLanguage']==code,f
            assert p.ld[1]['url']==domain+'/'+f.relative_to(site).parent.as_posix()+'/',f
            assert p.ld[1]['image']==domain+'/apps/assets/'+ble.shot(ble_locale,ble.GUIDES[topic][1]),f
            assert urlsplit(p.ld[1]['image']).path in p.links,f
        else:
            assert {d.get('data-outcome') for _,d in p.tags if 'data-outcome' in d}=={'off','away','ready','closed','maybe'},f
            assert tags.count('select')==4 and tags.count('form')==1
            assert all('/apps/assets/'+ble.shot(ble_locale,i) in p.links for i in ('01','03','04')),f
        if topic:
            assert p.ld[0]['screenshot']==[p.ld[1]['image']],f
            assert p.ld[2]['@type']=='BreadcrumbList' and p.ld[2]['itemListElement'][-1]['item']==p.ld[1]['url'],f
            assert any(href.endswith('/ble-finder/#check') for href in p.links),f
        else:
            assert p.ld[0]['screenshot']==[domain+'/apps/assets/'+ble.shot(ble_locale,n) for n in ('01','03','04')],f
    referral_scripts = [d for k,d in p.tags if k=='script' and d.get('src')=='/apps/assets/spectrum-referrals.js?v=2']
    assert len(referral_scripts)==int(slug=='spectrum-meter'),f
    if referral_scripts:
        assert 'defer' in referral_scripts[0] and (site/'apps/assets/spectrum-referrals.js').is_file(),f
    assert tags.count('title')==tags.count('h1')==1 and p.ld,f
    assert ('html',{'lang':code,**({'dir':'rtl'} if code in ('ar','fa') else {})}) in p.tags
    assert sum(k=='a' and 'hreflang' in d for k,d in p.tags)==len(names)
    assert all(v.strip() for v in translations[code]['ui'].values())
    supported=apps.get(slug,{}).get('languages',[])
    assert [d['data-language'] for k,d in p.tags if 'data-language' in d]==supported
    show_film=slug=='solwing-99' and not topic
    assert p.links.count('https://imho.run/')==int(show_film and code=='en'),f
    assert ('film' in p.ids)==show_film,f
    film_assets='/apps/assets/solwing-99/'
    for item in ('film.css?v=3','film.js?v=3'):
        assert p.links.count(film_assets+item)==int(show_film),f
    if show_film:
        language=code if code in solwing.FILMS else 'en'
        video,title=solwing.FILMS[language]
        watch='https://www.youtube.com/watch?v='+video
        assert p.links.count('#film')==p.links.count(film_assets+'pilot.jpg')==1,f
        assert not any('data-pl-poster' in d for _,d in p.tags),f
        assert [d['href'] for k,d in p.tags if d.get('class') in ('film-poster','film-youtube')]==[watch,watch],f
        assert 'select' not in tags and 'iframe' not in tags and 'film-label' not in p.ids,f
        assert not any('film-options' in d.get('class','') for _,d in p.tags),f
        assert any(d.get('id')=='film-title' and d['lang']==language for _,d in p.tags),f
        assert [d['data-pl-video'] for _,d in p.tags if 'data-pl-video' in d]==([solwing.FILMS['pl'][0]] if code=='en' else []),f
        if code=='en':
            film_dir=site/film_assets.lstrip('/')
            poster=(film_dir/'pilot.jpg').read_bytes()
            for locale in solwing.FILMS:
                assert (film_dir/f'{locale}.jpg').read_bytes()==poster,locale
    pixelpicked=[d for k,d in p.tags if k in ('a','img') and 'pixelpicked.com' in d.get('href',d.get('src',''))]
    show_pixelpicked=slug=='solwing-99' and not topic
    assert len(pixelpicked)==2*int(show_pixelpicked),f
    assert p.links.count('/apps/assets/badges/pixelpicked.css?v=10')==int(show_pixelpicked),f
    for locale,version in (('ja',2),('fr',3)):
        assert p.links.count(f'/apps/assets/badges/press-{locale}.css?v={version}')==int(show_pixelpicked and code==locale),f
    assert sum(d.get('class')=='press-pair' for k,d in p.tags)==int(show_pixelpicked and code=='fr'),f
    projpilot=[d for k,d in p.tags if k in ('a','img') and 'projpilot.com/' in d.get('href',d.get('src',''))]
    assert len(projpilot)==2*int(show_pixelpicked),f
    if projpilot:
        link,badge=projpilot
        assert link['id']=='projpilot' and link['target']=='_blank',f
        assert set(link['rel'].split())=={'noopener','noreferrer'},f
        assert badge['src']=='https://projpilot.com/badge/solwing-99-space-shooter.svg?theme=light&size=md',f
        assert 'ProjPilot' in badge['alt'] and badge['referrerpolicy']=='no-referrer',f
        assert (badge['width'],badge['height'])==('185','50'),f
    frontrow=[d for k,d in p.tags if k in ('a','img') and 'frontrow.games/' in d.get('href',d.get('src',''))]
    assert len(frontrow)==2*int(show_pixelpicked),f
    if frontrow:
        link,badge=frontrow
        assert link['id']=='frontrow' and link['target']=='_blank',f
        assert set(link['rel'].split())=={'noopener','noreferrer'},f
        assert badge['src']=='https://frontrow.games/badge/listed-light.png',f
        assert 'Front Row' in badge['alt'] and badge['referrerpolicy']=='no-referrer',f
        assert (badge['width'],badge['height'])==('200','56'),f
    game_digger=[d for k,d in p.tags if k in ('a','img') and 'thegamedigger.com/' in d.get('href',d.get('src',''))]
    assert len(game_digger)==2*int(show_pixelpicked),f
    if game_digger:
        link,badge=game_digger
        assert link['id']=='game-digger' and link['target']=='_blank',f
        assert set(link['rel'].split())=={'noopener','noreferrer'},f
        assert badge['src']=='https://thegamedigger.com/badge/featured-light.svg',f
        assert badge['alt']=='Featured on Game Digger' and badge['referrerpolicy']=='no-referrer',f
        assert (badge['width'],badge['height'])==('209','56'),f
    if pixelpicked:
        link,badge=pixelpicked
        assert link['href']=='https://pixelpicked.com/game/2Reeb3PPV72/solwing-99-space-shooter',f
        assert link['target']=='_blank' and {'noopener','noreferrer'}<=set(link['rel'].split()),f
        assert badge['src']=='https://api.pixelpicked.com/api/badges/2Reeb3PPV72/live.png?theme=light',f
        assert 'PixelPicked' in badge['alt'] and badge['referrerpolicy']=='no-referrer',f
        assert (badge['width'],badge['height'])==('250','54'),f
        intro=f.read_text().split('</section>',1)[0]
        before,row=intro.split('<div class="product-links">')
        assert before.index('class="btn primary"') < before.index('class="app-languages"') < before.index('<h2>'),f
        assert before.endswith('</p></div>') and '<div class="screens">' in row,f
        assert p.links.index('/apps/assets/badges/listings.css?v=6') < p.links.index('/apps/assets/badges/pixelpicked.css?v=10'),f
        group=row.split('</div>',1)[0]
        assert group.index('id="directory-title"') < group.index('id="pixelpicked"') < group.index('id="frontrow"') < group.index('id="game-digger"') < group.index('id="coverage-title"') < group.index('id="astig"'),f
        for key,label in zip(('directory-title','coverage-title'),solwing.LINK_LABELS[code],strict=True):
            assert group.count(f'aria-labelledby="{key}"')==1,f
            assert group.count(f'<span class="link-title" id="{key}">{escape(label)}</span>')==1,f
        assert '<span>Featured in</span>' not in group,f
    ideavalu=[d for k,d in p.tags if k in ('a','img') and 'ideavalu.com' in d.get('href',d.get('src',''))]
    assert len(ideavalu)==2*int(code=='ja' and slug=='spectrum-meter'),f
    if ideavalu:
        link,badge=ideavalu
        assert link['href']=='https://www.ideavalu.com/p/spectrum-meter' and link['target']=='_blank',f
        assert {'noopener','noreferrer'}<=set(link['rel'].split()),f
        assert badge['src']=='https://www.ideavalu.com/badge/spectrum-meter.svg' and 'IDEAVALU' in badge['alt'],f
        assert badge['referrerpolicy']=='no-referrer' and badge['width']=='224' and badge['height']=='56',f
    configured_text_links=translations[code]['apps'].get(slug,{}).get('textLinks', []) if not topic else []
    text_links=[d for k,d in p.tags if k=='a' and d.get('class')=='text-link']
    get_indie_apps=apps.get(slug,{}).get('getIndieApps') if not topic else None
    assert len(text_links)==len(configured_text_links)+bool(get_indie_apps),f
    version = {('en', 'skreela'): 6, ('ja', 'skreela'): 8, ('ja', 'ble-finder'): 9}.get((code, slug), 4)
    assert p.links.count(f'/apps/assets/badges/text-link.css?v={version}')==int(bool(text_links)),f
    if get_indie_apps:
        link=text_links[-1]
        assert link['id']=='get-indie-apps' and (link['lang'],link['dir'])==('en','ltr'),f
        assert link['href']=='https://getindieapps.com/app/'+get_indie_apps and link['target']=='_blank',f
        assert set(link['rel'].split())=={'noopener','noreferrer'} and 'data-locale-only' not in link,f
        assert '<span>Listed on</span> <strong>Get Indie Apps</strong></a>' in f.read_text().split('</section>',1)[0],f
    for link,text_link in zip(text_links,configured_text_links):
        assert link['href']==text_link['url'] and link['id']==text_link['id'],f
        assert link['target']=='_blank' and 'data-locale-only' in link,f
        assert set(link['rel'].split())=={'noopener','noreferrer'},f
        intro=f.read_text().split('</section>',1)[0]
        assert intro.index('class="app-languages"') < intro.index('class="text-link"'),f
        assert f"<span>{escape(text_link['label'])}</span> <strong>{escape(text_link['name'])}</strong></a>" in intro,f
    smart_links=[d for k,d in p.tags if k=='a' and 'smartphonology.it' in d.get('href','')]
    assert len(smart_links)==int(code=='it' and slug=='tunowave-radio'),f
    if smart_links:
        link=smart_links[0]
        assert link['href']=='https://www.smartphonology.it/' and 'rel' not in link,f
        assert link['aria-describedby'] in p.ids and 'smartphonology' in p.ids,f
        assert any(d.get('id')=='smartphonology' and 'data-locale-only' in d for k,d in p.tags),f
    review=apps.get(slug,{}).get('review')
    badges=[d for k,d in p.tags if k=='a' and d.get('class')=='review-badge']
    images=[d for k,d in p.tags if k=='img' and d.get('src','').startswith('/apps/assets/badges/')]
    mango=code=='ko' and slug in ('ble-finder','skreela') and not topic
    assert len(badges)==int(bool(review)) and len(images)==len(badges)+int(mango),f
    referrals=[d for k,d in p.tags if k=='a' and 'mangomarket.ai.kr' in d.get('href','')]
    hunt=slug in ('lunacycle','skreela','spectrum-meter','chef-scan') and not topic
    launches=[d for k,d in p.tags if k=='a' and d.get('id')=='producthunt']
    assert len(launches)==int(hunt) and len(referrals)==int(mango),f
    app_rater=apps.get(slug,{}).get('appRater') if not topic else None
    rater=[d for k,d in p.tags if k in ('a','img') and 'apprater.net' in d.get('href',d.get('src',''))]
    assert len(rater)==2*int(bool(app_rater)),f
    if rater:
        link,badge=rater
        assert link['id']=='apprater' and link['href']==f'https://apprater.net/a/{app_rater}',f
        assert link['target']=='_blank' and {'noopener','noreferrer'}<=set(link['rel'].split()),f
        assert badge['src']==f'https://apprater.net/badge/{app_rater}.svg' and badge['referrerpolicy']=='no-referrer',f
        assert apps[slug]['name'] in badge['alt'] and (badge['width'],badge['height'])==('202','44'),f
    ids=['mangomarket']*mango+['appnavi']*bool(appnavi)+['producthunt']*hunt+['apprater']*bool(app_rater)+[link['id'] for link in configured_text_links]+['get-indie-apps']*bool(get_indie_apps)
    assert p.links.count('/apps/assets/badges/listings.css?v=6')==int(bool(ids) or show_pixelpicked),f
    if hunt:
        assert launches[0]['href']==f'https://www.producthunt.com/posts/{slug}',f
        anchor = 'class="app-languages"' if apps[slug].get("languages") else 'class="btn primary"'
        intro = f.read_text().split("</section>",1)[0]
        assert intro.index(anchor) < intro.index('id="producthunt"'),f
        if slug != 'skreela':
            row=intro.split('<div class="product-links">',1)[1].split('</div>',1)[0]
            # Longer pages have no short instructions above this row.
            if 'overview' not in translations[code]['apps'][slug]:
                assert intro.index('</h2>') < intro.index('id="producthunt"'),f
            assert 'id="producthunt"' in row and ('class="review-badge"' in row)==bool(review),f
            if review:
                assert row.index('id="producthunt"') < row.index('class="review-badge"'),f
                assert '<svg' not in row.split('class="review-badge"',1)[1].split('</a>',1)[0],f
    if mango:
        link=referrals[0]
        service='blefinder' if slug=='ble-finder' else 'skreela'
        assert link['href']==f'https://www.mangomarket.ai.kr/service/{service}?ref={service}',f
        assert link['target']=='_blank' and {'sponsored','noopener','noreferrer'}<=set(link['rel'].split()),f
        assert images[0]['src']=='/apps/assets/badges/mangomarket.svg' and '검은망고' in images[0]['alt'],f
        assert images[0]['width']=='202' and images[0]['height']=='44',f
        assert apps[slug]['name'] in images[0]['alt'] and link['id']=='mangomarket' and 'data-locale-only' in link,f
    if ids:
        # Listing links open one row, directly below the app languages in a dark intro and
        # directly below the instructions elsewhere.
        holder,above=('listing-badges','</details>') if slug in ('ble-finder','skreela') else ('product-links','</p>')
        if (slug, code) == ('ble-finder', 'ja'):
            above = '</details></div>'
            assert [a['id'] for a in text_links] == ['suzaku-manga','suzaku','get-indie-apps'],f
        if (slug, code) == ('skreela', 'ja'):
            above = '</details>\n</div>'
        if 'overview' in translations[code]['apps'][slug]:
            above='</details>' if supported else '</a>'
        intro=f.read_text().split('</section>',1)[0]
        assert intro.count(f'<div class="{holder}">')==1,f
        before,row=intro.split(f'<div class="{holder}">')
        row=row.split('</div>',1)[0]
        assert before.rstrip().endswith(above) and re.findall(r'<a [^>]*?id="([^"]+)"',row)[:len(ids)]==ids,f
    if review:
        link=badges[0]
        assert link['href']==review['url'] and link['target']=='_blank',f
        assert {'noopener','noreferrer'}<=set(link['rel'].split()),f
        target=urlsplit(link['href'])
        assert target.scheme=='https' and target.hostname and not target.query,f
        assert images[0]['src']=='/apps/assets/badges/'+review['badge'],f
        label=translations[code]['ui']['englishReview'].format(publisher=review['publisher'])
        assert review['publisher'] in label and images[0]['alt']==link['title']==label,f
    assert tags.count('details')==(17 if slug=='ble-finder' and not topic else 1)+bool(supported)
    if slug=='ble-finder' and not topic:check_faq(p,code)
    assert len(alts)==len(languages)+1 and alts['en']==alts['x-default']
    for key,language in languages.items():
        path=('/apps/' if catalog else '/')+(key+'/' if key else '')+(route+'/' if route else '')
        assert alts[language]==domain+path and path in p.links,(f,path)
    if not catalog:
        assert tags.count('form') == 1
        featured_count = 5 if code == 'en' else 4
        assert tags.count('article') == featured_count, f
        if code == 'en':
            assert '/apps/clap-finder/' in p.links, f
        # The nine icon-only homepage links get their accessible names from the image.
        icons=[d for k,d in p.tags if k=='img' and d['src'].startswith('/apps/assets/icons/') and d.get('class')!='appicon']
        assert len(icons)==9,f
        for image in icons:
            app_name=apps[Path(image['src']).stem]['name']
            assert image['alt']==app_name and 'aria-hidden' not in image,(f,image)
        assert any(d.get('action')=='https://formspree.io/f/mjkrrewo' for k,d in p.tags)
        continue
    # The menu offers questions only on the pages of an app that has some, and then its own.
    base='/apps/'+('' if code=='en' else code.lower()+'/')
    menu=re.findall('href="([^"]*)"',f.read_text().split('<nav>',1)[1].split('</nav>',1)[0])
    questions=[]
    if slug in ('ble-finder','magnetometer','skreela') or 'overview' in translations[code]['apps'].get(slug,{}):
        overview=pages[site/base.strip('/')/slug/'index.html']
        questions=[f'{base}{slug}/#'+('faq' if 'faq' in overview.ids else 'topics')]
    assert len(menu)==2+len(questions) and menu[2:]==questions,(f,menu)
    if slug:
        # Four different other apps, linked in the language of the page.
        cards=[d['href'] for k,d in p.tags if k=='a' and d.get('class')=='card']
        assert len(set(cards))==len(cards)==4 and set(cards)<={f'{base}{key}/' for key in apps if key!=slug},(f,cards)
    assert len(play)==1
    a=apps.get(slug,apps['ble-finder'])
    params=dict(id=[a['id']],hl=[{'zh-Hans':'zh_CN','zh-Hant':'zh_TW'}.get(code,code.replace('-','_'))],utm_source=['diamond_dave'],utm_medium=['referral'],utm_campaign=[a['slug']])
    if slug in ('magnetometer','skreela'):
        params['utm_content']=['web-'+(topic or 'overview')]
    ref=play[0].pop('referrer')
    assert len(ref)==1 and parse_qs(ref[0])=={k:v for k,v in params.items() if k.startswith('utm_')},f
    assert play[0]==params,f
    if slug:
        privacy=policies.get(slug,{}).get(code,a['privacy'])
        assert p.links.count(privacy)==1 and p.ld[0]['downloadUrl'].endswith('id='+a['id']),f
        if slug in policies:
            assert 'https://sites.google.com/view/diamond-dave/home' not in p.links,f
            assert ('(English)' in f.read_text())==(code not in policies[slug]),f
        if slug not in ('ble-finder','magnetometer','skreela'):
            copy=translations[code]['apps'][slug]
            description=copy['summary']
            content=f.read_text()
            # Longer app pages show numbered steps in place of the short instructions
            # and lead the menu to their own questions.
            more=copy.get('overview')
            own=f.relative_to(site).parent.as_posix()
            assert ('faq' in p.ids)==('class="app-use"' in content)==(f'/{own}/#faq' in p.links)==bool(more),f
            assert p.links.count('/apps/assets/overview.css?v=1')==int(bool(more)),f
            start=f"<h2>{translations[code]['ui']['start']}</h2><p>{escape(copy['how'])}</p>"
            assert copy['how'].strip() and (start in content)==(not more),f
            if more:
                description=copy['intro']
                assert set(more)=={'use','steps','shows','points','questions'},f
                section=content.split('<section class="app-use">',1)[1].split('</section>',1)[0]
                for heading,rows,tag in ((more['use'],more['steps'],'ol'),(more['shows'],more['points'],'ul')):
                    assert heading.strip() and all(row.strip() for row in rows) and len(set(rows))==len(rows)>1,f
                    items=''.join(f'<li>{escape(row)}</li>' for row in rows)
                    assert f'<h2>{escape(heading)}</h2><{tag}>{items}</{tag}>' in section,f
                check_questions(more['questions'],(),content,escape,f)
                # Nothing else may stay in this part when a question or link is removed.
                section=content.split('<section class="app-questions" id="faq">',1)[1].split('</section>',1)[0]
                assert section.startswith(f"<h2>{translations[code]['ui']['questions']}</h2><div>"),f
                assert re.findall('<h3>(.*?)</h3>',section)==[escape(q['question']) for q in more['questions']],f
                assert section.count('<a ')==sum('link' in q for q in more['questions']),f
            if 'freeUse' in copy:
                offer=copy['freeUse']
                description=f'{copy["intro"]} {offer["heading"]}. {offer["text"]}'
                notice=f'<p class="free-use"><strong>{escape(offer["heading"])}</strong>{escape(offer["text"])}</p>'
                assert content.index(notice) < content.index('class="btn primary"'),f
                assert '/apps/assets/free-use.css' in p.links,f
            assert f"<p class=\"intro\">{escape(copy.get('intro',copy['summary']))}</p>" in content,f
            assert [d['content'] for k,d in p.tags if d.get('name')=='description']==[description],f
            assert p.ld[0]['description']==description,f
            tagline=copy.get('tagline') or copy['summary'].rstrip('.。।')
            page_title=copy.get('pageTitle') or f"{copy.get('title',a['name'])} · {tagline}"
            assert '<title>'+escape(page_title)+'</title>' in f.read_text(),f
            assert [d['content'] for k,d in p.tags if d.get('property')=='og:title']==[page_title],f
            assert len(p.ld[0]['screenshot'])==a['count']
            if code=='en' and slug in ('chef-scan','sumfall-10'):
                assert 'screenLabels' in copy,f
            if 'screenLabels' in copy:
                labels=copy['screenLabels']
                assert len(set(labels))==a['count'] and all(s.strip() for s in labels),f
                name=copy.get('title',a['name'])
                assert [d['alt'] for k,d in p.tags if k=='img' and d['src'].startswith('/apps/assets/shots/')]==[
                    f'{name} · {label}' for label in labels],f
            if 'title' in copy:
                assert p.ld[0]['name']==copy['title'] and '<h1>'+escape(copy['title'])+'</h1>' in f.read_text(),f
            if slug in ('chef-scan','solwing-99'):
                has_translation=code in supported or (code=='pt-BR' and 'pt' in supported)
                folder=code.lower()+'/' if has_translation and code!='en' else ''
                assert p.ld[0]['screenshot']==[
                    f'{domain}/apps/assets/shots/{folder}{slug}-{i}.webp' for i in range(1,a['count']+1)
                ],f
            for shot in p.ld[0]['screenshot']:
                assert urlsplit(shot).path in p.links
        for shot in p.ld[0]['screenshot']:
            assert (site/urlsplit(shot).path.lstrip('/')).is_file(),shot
    else:
        assert tags.count('article')==len(apps)
        cards=[d for k,d in p.tags if k=='article']
        for key,card in zip(order['apps'],cards):
            words={apps[key]['title'],translations['en']['apps'][key]['summary'],
                   *(word for language in {code,'en'} for part in ('all',key) for word in search[language][part])}
            assert all(word in card['data-keywords'] for word in words),(f,key)
        items=p.ld[1]['itemListElement']
        assert [item['name'] for item in items]==[
            translations[code]['apps'][key].get('title',apps[key]['title']) for key in order['apps']
        ],f
        assert [item['url'] for item in items]==[canonical+key+'/' for key in order['apps']],f
# Every app needs links from other app pages, not only from the app list.
for folder in languages:
    prefix=f'/apps/{folder}/' if folder else '/apps/'
    for slug in apps:
        linking=[other for other in apps if other!=slug
                 and f'{prefix}{slug}/' in pages[site/prefix.strip('/')/other/'index.html'].links]
        assert len(linking)>=3,(folder,slug,linking)
game=Audit()
game.feed((site/'sumfall/index.html').read_text())
assert analytics not in (site/'sumfall/index.html').read_text()
game_scripts=[d for k,d in game.tags if k=='script' and d.get('src')=='/apps/assets/ai-referrals.js']
assert len(game_scripts)==1 and game_scripts[0]['data-page']=='game'
assert game_scripts[0]['data-app']=='sumfall-10' and game_scripts[0]['data-package-id']==apps['sumfall-10']['id']
assert 'https://play.google.com/store/apps/details?id='+apps['sumfall-10']['id'] in game.links
def check_sitemap(filename, urls):
    ns='{http://www.sitemaps.org/schemas/sitemap/0.9}'
    urlset=xml.parse(site/filename).getroot()
    assert urlset.tag==ns+'urlset',filename
    locs=[el.text for el in urlset.findall(f'{ns}url/{ns}loc')]
    assert len(urlset)==len(locs)==len(urls) and set(locs)==urls,filename

check_sitemap('sitemap.xml',expected)
app_urls={f'{domain}/apps/{slug}/' for slug in list(order['apps'])[:15]}
assert len(app_urls)==15 and app_urls<=expected
check_sitemap('sitemap-apps.xml',app_urls)
print('Passed:',len(pages),'pages,',len(apps),'apps,',sum(len(doc.links) for doc in pages.values()),'references.')
