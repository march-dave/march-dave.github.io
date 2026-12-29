const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const vm = require('node:vm');

const root = join(__dirname, '..');
const script = readFileSync(join(root, 'apps/assets/site.js'), 'utf8');
const read = file => JSON.parse(readFileSync(join(__dirname, file), 'utf8'));
const languages = Object.keys(read('languages.json'));
const count = Object.keys(read('order.json').apps).length;
const entities = { amp: '&', lt: '<', gt: '>', quot: '"', '#x27': "'" };
const plain = html => html.replace(/<[^>]*>/g, '').replace(/&(\w+|#x27);/g, (all, name) => entities[name] ?? all);

// Runs the page's own script on the cards of a built app list.
function openList(language, intl = Intl) {
  const folder = language === 'en' ? '' : language.toLowerCase();
  const html = readFileSync(join(root, 'apps', folder, 'index.html'), 'utf8');
  const listeners = {};
  const element = more => ({
    listeners: {}, addEventListener(type, fn) { this.listeners[type] = fn; }, focus() {}, ...more
  });
  const cards = [...html.matchAll(/<article data-group="(\w+)" data-keywords="([^"]*)">(.*?)<\/article>/gs)]
    .map(([, group, keywords, content]) => ({
      slug: content.match(/href="[^"]*\/([^/"]+)\/"/)[1], hidden: false,
      dataset: { group, keywords: plain(keywords) }, textContent: plain(content)
    }));
  const tabs = [...html.matchAll(/<button type="button" data-category="(\w+)" aria-pressed="(\w+)">/g)]
    .map(([, category, pressed]) => element({
      dataset: { category }, pressed,
      getAttribute() { return this.pressed; }, setAttribute(name, value) { this.pressed = value; }
    }));
  const clear = element();
  const ids = { results: {}, empty: { hidden: true, querySelector: () => clear } };
  const controls = { hidden: true };
  const search = element({ value: '' });
  const document = {
    documentElement: { lang: language }, addEventListener() {},
    getElementById: id => ids[id] ?? null,
    querySelector: selector => ({ '#search': search, '.controls': controls })[selector] ?? null,
    querySelectorAll: selector => ({ '#catalog article': cards, 'button[data-category]': tabs })[selector] ?? []
  };
  const window = { addEventListener: (type, fn) => { listeners[type] = fn; } };
  vm.runInNewContext(script, { document, window, location: { hash: '' }, Intl: intl });
  const found = () => cards.filter(card => !card.hidden).map(card => card.slug);
  return {
    cards, tabs, clear, search, controls, ids, listeners, found,
    find(text) { search.value = text; search.listeners.input(); return found(); }
  };
}

// What people type, not only what the cards say. The app has to be one of at most three results.
const searches = {
  en: { earbuds: 'ble-finder', 'find my phone': 'clap-finder', 'light meter app': 'spectrum-meter',
    'free radio app': 'tunowave-radio', Screenshots: 'skreela', 'wi-fi speed': 'wifipulse-launcher' },
  ko: { 이어폰: 'ble-finder', 에어팟: 'ble-finder', '녹음 어플': 'echonote', 라디오앱: 'tunowave-radio',
    화면녹화: 'skreela', 조도계: 'spectrum-meter', '버스 시간표': 'toronto-transit-tracker' },
  ja: { イヤホン: 'ble-finder', すくしょ: 'skreela', ラジオアプリ: 'tunowave-radio', 神経衰弱: 'memory-card-game' },
  'zh-Hans': { 录屏: 'skreela', 找耳机: 'ble-finder', 充电动画: 'vibe-volt', 今晚吃什么: 'dinner-spinner' },
  'zh-Hant': { 螢幕截圖: 'skreela', 藍牙耳機: 'ble-finder', 多倫多地鐵: 'toronto-transit-tracker' },
  es: { 'donde esta mi movil': 'clap-finder', imanes: 'magnetometer', 'euros a dolares': 'currency-converter' },
  'pt-BR': { 'print da tela': 'skreela', 'detector de metais': 'magnetometer', 'treinar memoria': 'memory-card-game' },
  fr: { "capture d'ecran": 'skreela', 'ecouteurs perdus': 'ble-finder', 'on mange quoi': 'dinner-spinner' },
  de: { Kopfhörer: 'ble-finder', MASSBAND: 'ar-measure-toolbox', 'handy zu heiss': 'prismmonitor' },
  it: { 'cuffie perse': 'ble-finder', calamita: 'magnetometer', 'cosa mangio stasera': 'dinner-spinner' },
  id: { 'tangkapan layar': 'skreela', 'telat haid': 'lunacycle', 'cari hp': 'clap-finder' },
  hi: { 'फोन गरम': 'prismmonitor', 'मेटल डिटेक्टर': 'magnetometer', 'screen recorder': 'skreela' },
  ar: { 'ساعه ذكيه': 'ble-finder', 'لقطة شاشة': 'skreela', 'سعر الدولار': 'currency-converter' },
  tr: { 'ekran kaydi': 'skreela', KULAKLIK: 'ble-finder', 'telefon isiniyor': 'prismmonitor' },
  ro: { 'casti pierdute': 'ble-finder', 'curs valutar': 'currency-converter', 'captura de ecran': 'skreela' },
  hu: { fulhallgato: 'ble-finder', képernyőfotó: 'skreela', 'mit fozzek ma': 'dinner-spinner' },
  ru: { наушники: 'ble-finder', скриншот: 'skreela', 'курс доллара': 'currency-converter' },
  th: { หูฟังหาย: 'ble-finder', แคปหน้าจอ: 'skreela', แอปวิทยุ: 'tunowave-radio' },
  vi: { 'den pin': 'ray-craft', 'chup man hinh': 'skreela', 'tai nghe': 'ble-finder' },
  fa: { 'اسكرين شات': 'skreela', 'نرخ ارز': 'currency-converter', 'ساعت هوشمند': 'ble-finder' }
};

test('everyday searches lead to the right app in every language', () => {
  assert.deepEqual(Object.keys(searches), languages);
  for (const [language, expected] of Object.entries(searches)) {
    const list = openList(language);
    assert.equal(list.cards.length, count);
    assert.equal(list.controls.hidden, false);
    for (const [text, slug] of Object.entries(expected)) {
      const found = list.find(text);
      assert.ok(found.includes(slug) && found.length <= 3, `${language}: ${text} → ${found}`);
      assert.equal(list.ids.results.textContent, String(found.length));
    }
  }
});

test('the app stays in the list while a Korean word is typed', () => {
  const list = openList('ko');
  for (const typed of ['ㅅ', '스', '슼', '스크', '스클', '스크리', '스크린', '스크린ㅅ', '스크린샤', '스크린샷'])
    assert.ok(list.find(typed).includes('skreela'), typed);
});

// No app does any of this. "app" and "for Android" fit every app, other words only begin like theirs.
const missing = {
  en: ['translator', 'translator app', 'translator for Android', 'free vpn'],
  ko: ['번역', '번역 앱', '드라마', '은행', '운동', '송금', '무료 가계부'],
  ja: ['ドラマ', 'タクシー', '翻訳アプリ'],
  'zh-Hans': ['翻译软件'],
  de: ['Übersetzer für Android']
};

test('searches for something else find nothing', () => {
  for (const [language, texts] of Object.entries(missing)) {
    const list = openList(language);
    for (const text of texts) assert.deepEqual(list.find(text), [], `${language}: ${text}`);
  }
});

test('the button of an empty list brings all apps back', () => {
  const list = openList('en');
  assert.deepEqual(list.find('translator'), []);
  assert.equal(list.ids.empty.hidden, false);
  list.clear.listeners.click();
  assert.equal(list.search.value, '');
  assert.equal(list.found().length, count);
  assert.equal(list.ids.empty.hidden, true);
  for (const nothing of ['', ' ', ' - ']) assert.equal(list.find(nothing).length, count);
});

test('a category and a search narrow the list together', () => {
  const list = openList('en');
  const games = list.tabs.find(tab => tab.dataset.category === 'games');
  games.listeners.click();
  assert.ok(list.found().length < 10 && list.found().includes('solwing-99'));
  assert.deepEqual(list.find('spaceship'), ['solwing-99']);
  assert.deepEqual(list.find('earbuds'), []);
  // Back from another page: the browser restores the text, not the hidden cards.
  list.cards.forEach(card => { card.hidden = false; });
  list.listeners.pageshow();
  assert.deepEqual(list.found(), []);
  // The button of the empty list leaves the category too.
  list.clear.listeners.click();
  assert.equal(list.found().length, count);
});

test('short words, plurals, apostrophes and words without spaces', () => {
  const list = openList('en');
  assert.deepEqual(list.find('tram'), ['toronto-transit-tracker']);
  assert.deepEqual(list.find('ram'), ['prismmonitor']);
  assert.deepEqual(list.find('flashlights'), ['ray-craft']);
  assert.deepEqual(list.find('findmyphone'), ['clap-finder']);
  assert.deepEqual(openList('fr').find("l'aimant"), ['magnetometer']);
  assert.ok(openList('fa').find('دی‌جی').includes('vibe-deckfuse'));
});

test('older browsers without Intl.Segmenter can search too', () => {
  const list = openList('zh-Hans', { DisplayNames: Intl.DisplayNames });
  assert.deepEqual(list.find('截图'), ['skreela']);
  assert.deepEqual(list.find('截图软件'), []);
  assert.deepEqual(openList('zh-Hans').find('截图软件'), ['skreela']);
});
