const { test } = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const script = name => readFileSync(join(__dirname, '../apps/assets/ble-finder/', name+'.js'), 'utf8');
const origin = 'https://march-dave.github.io';
const guide = '/apps/ko/ble-finder/';

function visit(query, referrer = '', id = 'com.blefinder', path = guide) {
  const calls = [], handlers = {};
  const window = {gtag: (...args) => calls.push(args)};
  const button = {
    href: 'https://play.google.com/store/apps/details?id='+id+'&hl=ko&utm_source=diamond_dave&utm_medium=referral&utm_campaign=ble-finder',
    addEventListener(event, fn) { handlers[event] = fn; }
  };
  const anchors = ['/apps/ble-finder/#guide',guide+'one-earbud/', '/apps/ko/chef-scan/', 'https://www.mangomarket.ai.kr/service/blefinder?ref=blefinder']
    .map(url => ({href:new URL(url, origin).href, matches:()=>false}));
  const document = {
    querySelector: selector => selector === '.ble-article' ? path.endsWith('one-earbud/') : button,
    querySelectorAll: () => anchors, referrer
  };
  vm.runInNewContext(script('referrals'), {document, window, URL, URLSearchParams, location:new URL(path+query,origin)});
  return {play:new URL(button.href), anchors:anchors.map(a=>new URL(a.href)), calls, handlers, window};
}

test('only recognized names survive topic and language links, with one encoded Play referrer', () => {
  const {play,anchors}=visit('?utm_source=ChatGPT.com&ref=reddit&name=private&referrer=bad&hl=bad','https://www.youtube.com/');
  assert.equal(anchors[0].href,origin+'/apps/ble-finder/?ref=chatgpt.com#guide');
  assert.equal(anchors[1].href,origin+guide+'one-earbud/?ref=chatgpt.com');
  assert.equal(anchors[2].search,'');
  assert.equal(anchors[3].search,'?ref=blefinder');
  const ref = play.searchParams.getAll('referrer');
  assert.equal(ref.length,1);
  const tags = new URLSearchParams(ref[0]);
  assert.deepEqual(Object.fromEntries(tags),{utm_source:'chatgpt.com',utm_medium:'referral',utm_campaign:'ble-finder',utm_content:'web-overview'});
  for (const [key,value] of tags) assert.deepEqual(play.searchParams.getAll(key),[value]);
  assert.equal(play.searchParams.get('hl'),'ko');
  assert.ok(!play.href.includes('private') && !play.href.includes('bad'));
  const detail=visit(anchors[1].search, origin, 'com.blefinder', anchors[1].pathname);
  assert.equal(detail.play.searchParams.get('utm_content'),'web-one-earbud');
  assert.equal(detail.play.searchParams.get('utm_source'),'chatgpt.com');
});
test('allowlisted hosts match exactly or by subdomain without affecting other apps',()=>{
  for (const [ref,source] of [
    ['https://chatgpt.com/','chatgpt.com'], ['https://www.mangomarket.ai.kr/','mangomarket'],
    ['https://notchatgpt.com/','diamond_dave'], ['https://chatgpt.com.example.org/','diamond_dave'],
    ['','diamond_dave']
  ]) assert.equal(visit('?utm_source=email%40example.org',ref).play.searchParams.get('utm_source'),source);
  const other=visit('?ref=chatgpt.com','','com.spectrummeter');
  assert.equal(other.play.searchParams.has('referrer'),false);
  assert.deepEqual(other.handlers,{});
});
test('only activation and middle-click trigger a website click event',()=>{
  const state=visit('?ref=chatgpt.com');
  state.handlers.auxclick({type:'auxclick',button:2});
  assert.equal(state.calls.length,0);
  state.handlers.click({type:'click'});
  state.handlers.auxclick({type:'auxclick',button:1});
  assert.deepEqual(state.calls.map(a=>a[1]),['ble_play_click','ble_play_click']);
  assert.equal(state.calls[0][2].link_url,state.play.href);
  delete state.window.gtag;
  state.handlers.click({type:'click'});
});
test('only keyboard focus scrolls a badge into view', () => {
  const handlers = {}, calls = [];
  const row = {addEventListener: (event, fn) => { handlers[event] = fn; }};
  const document = {
    querySelector: q => q === '.hero > .listing-badges' ? row : null,
    getElementById: () => null
  };
  vm.runInNewContext(script('guide'), {document});
  for (const keyboard of [false, true]) {
    handlers.focusin({target: {
      matches: selector => keyboard && selector === 'a:focus-visible',
      scrollIntoView: opts => calls.push([opts.block, opts.inline])
    }});
    assert.equal(calls.length, Number(keyboard));
  }
  assert.deepEqual(calls, [['nearest', 'nearest']]);
});
test('each decision provides one local answer, hides stale advice and ignores a hidden case',()=>{
  const handlers={}, labels={}, cased={};
  let focused;
  const controls = Object.fromEntries(['device','power','case','near'].map(name=>['#check-'+name,{
    value:'',parentElement:cased,focus:()=>{ focused=name; }
  }]));
  const form = {querySelector:s=>controls[s],addEventListener:(event,fn)=>{ handlers[event]=fn; }};
  const outcomes = ['off','away','closed','maybe','ready'].map(outcome=>({dataset:{outcome}}));
  const result = {querySelectorAll:()=>outcomes,querySelector:()=>labels,focus(){}};
  const panel = {querySelector:q=>q==='form'?form:result};
  const document = {getElementById:()=>panel,querySelector:q=>q==='.hero > .listing-badges'?null:{href:q,textContent:q}};
  let afterReset;
  vm.runInNewContext(script('guide'),{document,setTimeout:fn=>{ afterReset=fn; }});
  for (const [device,power,lid,near,expected,topic] of [
    ['Galaxy Buds','yes','yes','yes','closed','galaxy-buds'],
    ['AirPods','no','yes','no','off','airpods-android'],
    ['earbud','yes','no','yes','ready','one-earbud'],
    ['earbud','yes','unsure','yes','maybe','one-earbud'],
    ['watch','yes','yes','yes','ready','smartwatch'],
    ['other','yes','yes','no','away','free-scanner'],
    ['other','unsure','yes','yes','maybe','free-scanner']
  ]) {
    [controls['#check-device'].value,controls['#check-power'].value,controls['#check-case'].value,controls['#check-near'].value]=[device,power,lid,near];
    handlers.change();
    assert.ok(result.hidden);
    assert.equal(cased.hidden,['watch','other'].includes(device));
    handlers.submit({preventDefault(){}});
    assert.equal(result.hidden,false);
    assert.deepEqual(outcomes.filter(o=>!o.hidden).map(o=>o.dataset.outcome),[expected]);
    assert.ok(labels.href.includes(topic));
  }
  controls['#check-device'].value='earbud';
  handlers.change();
  assert.equal(cased.hidden,false);
  handlers.reset();
  for (const field of Object.values(controls)) field.value='';
  afterReset();
  assert.ok(result.hidden && cased.hidden && controls['#check-case'].disabled);
  assert.equal(focused,'device');
  // Once site.js has replaced the selects, the first combobox takes the focus instead.
  controls['[role=combobox]']={focus:()=>{ focused='combobox'; }};
  afterReset();
  assert.equal(focused,'combobox');
});
