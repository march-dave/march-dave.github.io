"""Verify offline navigation, metadata, language, UTM tags and deployment settings."""
from html.parser import HTMLParser
from pathlib import Path
import csv
import json
import re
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
        if name=='img':assert 'alt' in d
        self.schema=d.get('type')=='application/ld+json'
    def handle_data(self,d):
        if self.schema:self.ld.append(json.loads(d))
        if self.faq_field:self.faq[self.faq_id][self.faq_field]+=d
    def handle_endtag(self,name):
        if name=='script':self.schema=False
        if name=='details':self.faq_id=None
        if name==self.faq_field:self.faq_field=None
domain='https://march-dave.github.io'
languages={'':'en','ko':'ko','es':'es','ja':'ja','pt-br':'pt-BR'}
faq_languages=('en','ko','ja','es','pt-BR')
with (root/'faq.tsv').open(encoding='utf8') as stream:
    faq_rows=list(csv.reader(stream,delimiter='\t'))
assert len(faq_rows)==16
def check_faq(doc,code):
    n=faq_languages.index(code)
    assert list(doc.faq)==[row[0] for row in faq_rows],code
    for row in faq_rows:
        key=row[0]
        q,a=doc.faq[key]['summary'],doc.faq[key]['p']
        assert (q,a)==(row[1+n],row[1+len(faq_languages)+n]),(code,key)
        assert q.endswith(('?', '？')) and a and not a.endswith(('?', '？')),(code,key,q)
        for text in (q,a):
            assert bool(re.search('[가-힣]',text))==(code=='ko'),(code,key,text)
            assert bool(re.search('[ぁ-んァ-ン]',text))==(code=='ja'),(code,key,text)
        assert q.startswith('¿')==(code=='es'),(code,key,q)
pages={}
for f in [*site.glob('index.html'),*site.glob('*/index.html'),*(site/'apps').glob('*/index.html'),*(site/'apps').glob('*/*/index.html')]:
    if f.parent.name=='sumfall':continue
    doc=Audit()
    doc.feed(f.read_text())
    pages[f]=doc
assert len(pages)==len(languages)*(len(apps)+2),len(pages)
expected={domain+'/sumfall/'}
for f,p in pages.items():
    parts=list(f.relative_to(site).parts[:-1])
    catalog=bool(parts and parts[0]=='apps')
    if catalog:parts.pop(0)
    locale=parts.pop(0) if parts and parts[0] in languages else ''
    code=languages[locale]
    slug=parts[0] if parts else ''
    tags=[k for k,_ in p.tags]
    assert tags.count('title')==tags.count('h1')==1 and p.ld,f
    assert ('html',{'lang':code}) in p.tags
    assert tags.count('details')==(17 if slug=='ble-finder' else 1)
    if slug=='ble-finder':check_faq(p,code)
    canonical=domain+'/'+f.relative_to(site).as_posix().removesuffix('index.html')
    expected.add(canonical)
    assert [d['href'] for k,d in p.tags if d.get('rel')=='canonical']==[canonical]
    alts={d['hreflang']:d['href'] for k,d in p.tags if d.get('rel')=='alternate'}
    assert len(alts)==len(languages)+1 and alts['en']==alts['x-default']
    for key,language in languages.items():
        path=('/apps/' if catalog else '/')+(key+'/' if key else '')+(slug+'/' if slug else '')
        assert alts[language]==domain+path and path in p.links,(f,path)
    play=[]
    for raw in p.links:
        u=urlsplit(raw)
        if u.scheme:
            assert u.scheme in ('tel','https')
            if u.netloc=='play.google.com' and u.path.endswith('/details'):
                play.append(parse_qs(u.query))
            if u.netloc!='march-dave.github.io':continue
        if u.path.startswith('/'): dest=site/u.path.lstrip('/')
        else:dest=(f.parent/u.path).resolve() if u.path else f
        if dest.is_dir():dest=dest/'index.html'
        assert dest.is_relative_to(site) and dest.is_file(),(f,dest)
        if u.fragment:assert u.fragment in pages[dest].ids,(f,raw)
    if not catalog:
        assert tags.count('form')==1 and tags.count('article')==4
        assert any(d.get('action')=='https://formspree.io/f/mjkrrewo' for k,d in p.tags)
        continue
    assert len(play)==1
    a=apps.get(slug,apps['ble-finder'])
    assert play[0]==dict(id=[a['id']],hl=[code.replace('-','_')],utm_source=['diamond_dave'],utm_medium=['referral'],utm_campaign=[a['slug']]),f
    if slug:
        assert a['privacy'] in p.links and p.ld[0]['downloadUrl'].endswith('id='+a['id'])
        for shot in p.ld[0]['screenshot']:
            assert (site/urlsplit(shot).path.lstrip('/')).is_file(),shot
    else:assert tags.count('article')==len(apps)
locs=[el.text for el in xml.parse(site/'sitemap.xml').iterfind('.//{*}loc')]
assert len(locs)==len(set(locs)) and set(locs)==expected
print('Passed:',len(pages),'pages,',len(apps),'apps,',sum(len(doc.links) for doc in pages.values()),'references.')
