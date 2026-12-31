const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const vm = require('node:vm');
const code = readFileSync(join(__dirname, '../apps/assets/skreela/guide.js'), 'utf8');

function visit(search, aiSource, analytics=true, badges=null) {
  const root='https://march-dave.github.io';
  const page='/apps/skreela/blur-screenshot/';
  const query = new URLSearchParams({
    id:'com.skreela.app', hl:'en', utm_source:aiSource||'diamond_dave',
    utm_medium:'referral', utm_campaign:'skreela', utm_content:'web-blur-screenshot'
  });
  const current = 'https://play.google.com/store/apps/details?'+query;
  const play={href:current, dataset:{aiSource}, addEventListener(name,fn){this[name]=fn;}};
  const paths=['/apps/skreela/#topics', '/apps/ko/skreela/blur-screenshot/',
    '/apps/assets/skreela/en-edit.webp','/apps/ko/ble-finder/','/apps/skreela/?ai_ref=chatgpt.com'];
  const links=paths.map(path=>({href:root+path}));
  const events=[];
  const document={querySelector:selector=>selector.startsWith('a.btn')?play:badges,querySelectorAll:()=>links};
  const window=analytics ? {gtag:(...args)=>events.push(args)} : {};
  vm.runInNewContext(code, {window,document,location:{href:root+page+search}, URL,URLSearchParams});
  return {current,play,events,links:links.map(link=>link.href.slice(root.length)),paths};
}

test('keyboard focus reveals the full listing on narrow screens without moving a wide row',()=>{
  const badges={scrollWidth:530,clientWidth:320,addEventListener(name,fn){this[name]=fn;}};
  visit('',null,false,badges);
  const calls=[];
  const target={matches:selector=>selector===':focus-visible',scrollIntoView:opts=>calls.push({...opts})};
  badges.focusin({target});
  badges.focusin({target:{...target,matches:()=>false}});
  badges.clientWidth=530;
  badges.focusin({target});
  assert.deepEqual(calls,[{block:'nearest',inline:'nearest'}]);
});

test('only an approved campaign survives topic and language changes',()=>{
  for (const source of ['youtube','instagram','reddit','tiktok']) {
    const {play,links,paths}=visit('?ref='+source+'&unrelated=private');
    const query = new URL(play.href).searchParams;
    assert.equal(query.get('id'),'com.skreela.app');
    assert.equal(query.get('hl'),'en');
    assert.equal(query.get('utm_source'),source);
    const ref = new URLSearchParams(query.get('referrer'));
    assert.equal(ref.get('utm_content'),'web-blur-screenshot');
    for (const key of ['utm_source','utm_medium','utm_campaign','utm_content']) {
      assert.equal(ref.get(key),query.get(key));
    }
    assert.equal(play.href.includes('private'),false);
    assert.equal(links[0],'/apps/skreela/?ref='+source+'#topics');
    assert.equal(links[1],paths[1]+'?ref='+source);
    assert.deepEqual(links.slice(2),paths.slice(2));
  }
});
test('regular, unknown and AI-tagged links keep their existing attribution',()=>{
  for(const [url,ai] of [[''],['?ref=untrusted'],['?utm_source=unknown&ref=youtube'],['?ref=youtube','chatgpt.com']]) {
    const {play,current,links,paths}=visit(url,ai);
    assert.equal(play.href,current);
    assert.deepEqual(links,paths);
  }
});
test('the existing website tag receives only outbound click actions',()=>{
  const {play,events}=visit('?utm_source=youtube');
  play.auxclick({type:'auxclick',button:2});
  assert.equal(events.length,0);
  play.click({type:'click'});
  play.auxclick({type:'auxclick',button:1});
  assert.equal(events.length,2);
  for(const event of events){
    assert.equal(event[1],'skreela_play_click');
    assert.equal(event[2].link_url,play.href);
  }
  visit('',null,false).play.click({type:'click'});
});
