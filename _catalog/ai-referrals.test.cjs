const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const vm = require('node:vm');
const apps = require('./apps.json');
const script = new vm.Script(readFileSync(join(__dirname, '../apps/assets/ai-referrals.js'), 'utf8'));
const origin = 'https://march-dave.github.io';
const sources = ['chatgpt.com','gemini.google.com','perplexity.ai','copilot.microsoft.com','claude.ai'];

function visit({app='chef-scan',page='overview',referrer='',query='',type='navigate',analytics=true,wrong=false}={}) {
  const item = apps.find(a=>a.slug===app);
  const packageId = item?.id;
  const canonical = origin + (page==='home' ? '/ko/' : '/apps/ko/'+(page==='catalog' ? '' : app+'/'));
  const handlers = {}, events = [];
  const button = {
    href:'https://play.google.com/store/apps/details?id='+(wrong?'other':packageId)+'&hl=ko&utm_source=diamond_dave&utm_campaign='+app,
    dataset:{}, addEventListener:(type,fn)=>{handlers[type]=fn;}
  };
  const links = ['/','/apps/ko/#apps','/apps/ja/chef-scan/','/sumfall/',
    '/apps/tunowave-radio/privacy/','/apps/assets/icon.webp','//elsewhere.org/','/apps/ble-finder/?ref=reddit']
    .map(href=>({href:new URL(href,origin).href}));
  const document = {
    currentScript:{dataset:{app:app||undefined,packageId,page}},
    documentElement:{lang:'ko'},referrer,
    querySelector:()=>({href:canonical}),
    querySelectorAll:selector=>selector.includes('play.google.com')?[button]:links
  };
  const window={performance:{getEntriesByType:()=>[{type}]}};
  if(analytics)window.gtag=(action,name,params)=>events.push({action,name,...params});
  script.runInNewContext({document,window,URL,URLSearchParams,location:new URL(canonical+query)});
  return {events,handlers,play:new URL(button.href),links:links.map(a=>new URL(a.href,canonical))};
}

test('all catalog apps and all five services get one consistent campaign and a click, never an install',()=>{
  for(const {slug,id} of apps) for (const source of sources) {
    const {play,handlers,events}=visit({app:slug,referrer:'https://'+source+'/private?query=secret'});
    const tags = {utm_source:source,utm_medium:'referral',utm_campaign:slug,utm_content:'web-overview'};
    assert.equal(play.searchParams.get('id'),id);
    assert.equal(play.searchParams.get('hl'),'ko');
    for(const [key,value] of Object.entries(tags))assert.deepEqual(play.searchParams.getAll(key),[value]);
    assert.deepEqual(play.searchParams.getAll('referrer'),[new URLSearchParams(tags).toString()]);
    handlers.auxclick({type:'auxclick',button:2});
    assert.deepEqual(events.map(e=>e.name),['ai_landing','ai_app_view']);
    handlers.click({type:'click'});
    assert.equal(events.length,3);
    assert.equal(events[2].name,'ai_play_click');
    assert.equal(events[2].link_url,play.href);
    assert.ok(events.every(e=>e.content_group===source+' / '+slug && e.site_language==='ko'));
    assert.doesNotMatch(JSON.stringify(events),/secret|private/);
  }
});

test('ignore unknown sources, misleading domains, generic search, copied internal tags and unrelated links',()=>{
  for (const referrer of ['','https://google.com/','https://www.bing.com/','https://chatgpt.com.example.net/',
    'https://fakeclaude.ai/','https://perplexity.ai@example.com/','http://gemini.google.com/','invalid']) {
    const {events,links,play,handlers}=visit({referrer,query:'?ai_ref=chatgpt.com'});
    assert.deepEqual(events,[]);
    assert.equal(links[0].search,'');
    assert.equal(play.searchParams.get('utm_source'),'diamond_dave');
    assert.equal(handlers.click,undefined);
  }
  const other=visit({query:'?ref=claude',wrong:true});
  assert.equal(other.handlers.click,undefined);
  assert.equal(other.play.searchParams.get('utm_source'),'diamond_dave');
  assert.equal(visit({referrer:'https://chatgpt.com',query:'?ref=fazier'}).events.length,0);
});

test('carry a service from the home page across internal links without carrying raw tags or counting extra arrivals',()=>{
  const home=visit({app:'',page:'home',query:'?utm_source=ChatGPT&ref=gemini&name=secret&referrer=bad&hl=de'});
  assert.deepEqual(home.events.map(e=>e.content_group),['chatgpt.com / home']);
  assert.equal(home.links[1].href,origin+'/apps/ko/?ai_ref=chatgpt.com#apps');
  assert.equal(home.links[2].search,'?ai_ref=chatgpt.com');
  assert.equal(home.links[3].search,'?ai_ref=chatgpt.com');
  assert.deepEqual(home.links.slice(4).map(a=>a.search),['','','','?ref=reddit']);
  const next=visit({query:home.links[1].search,referrer:origin+'/',app:'ble-finder',page:'one-earbud'});
  assert.deepEqual(next.events.map(e=>e.name),['ai_app_view']);
  assert.equal(next.play.searchParams.get('utm_content'),'web-one-earbud');
  assert.equal(next.play.searchParams.get('utm_source'),'chatgpt.com');
  assert.equal(next.events[0].ai_method,'internal');
  assert.equal(visit({referrer:origin,query:'?ai_ref=unknown'}).events.length,0);
  assert.equal(visit({query:'?utm_source=chatgpt',type:'reload'}).events.length,0);
  assert.equal(visit({query:'?ref=gemini',type:'back_forward'}).events.length,0);
});

test('catalog arrival is separate from a BLE Finder click, and analytics can be blocked',()=>{
  const {events,handlers}=visit({app:'ble-finder',page:'catalog',referrer:'https://chat.openai.com/'});
  handlers.auxclick({type:'auxclick',button:1});
  assert.deepEqual(events.map(e=>e.content_group),['chatgpt.com / catalog','chatgpt.com / ble-finder']);
  assert.equal(visit({referrer:'https://www.perplexity.ai/'}).events[0].ai_source,'perplexity.ai');
  const state=visit({query:'?utm_source=copilot',analytics:false});
  state.handlers.click({type:'click'});
  assert.equal(state.play.searchParams.get('utm_source'),'copilot.microsoft.com');
  const game=visit({page:'game',app:'sumfall-10',query:'?ref=claude'});
  game.handlers.click({type:'click'});
  assert.deepEqual(game.events,[]);
  assert.equal(game.play.searchParams.get('utm_content'),'web-game');
});
