const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const vm = require('node:vm');

const site = 'https://march-dave.github.io';
const page = site + '/apps/spectrum-meter/';
const script = readFileSync(join(__dirname, '../apps/assets/spectrum-referrals.js'), 'utf8');
const play = 'https://play.google.com/store/apps/details?id=com.spectrummeter&hl=en' +
  '&utm_source=diamond_dave&utm_medium=referral&utm_campaign=spectrum-meter';

function openPage(query = '', referrer = '', href = play) {
  const listeners = {};
  const hits = [];
  const button = { href, addEventListener: (type, fn) => { listeners[type] = fn; } };
  const ko = { href: site + '/apps/ko/spectrum-meter/#main' };
  const document = { referrer, querySelector: () => button, querySelectorAll: () => [ko] };
  const window = { gtag: (...args) => hits.push(args) };
  vm.runInNewContext(script, { document, window, location: new URL(page + query), URL, URLSearchParams });
  return { url: new URL(button.href), ko: new URL(ko.href), listeners, hits, window };
}

function tags(url, source, medium = 'referral', campaign = 'spectrum-meter') {
  const expected = { utm_source: source, utm_medium: medium, utm_campaign: campaign };
  const params = url.searchParams;
  for (const [key, value] of Object.entries(expected)) assert.deepEqual(params.getAll(key), [value]);
  assert.equal(params.get('id'), 'com.spectrummeter');
  assert.equal(params.get('hl'), 'en');
  assert.deepEqual(params.getAll('referrer'), [new URLSearchParams(expected).toString()]);
}

test('Fazier survives a language switch without leaking the rest of the URL', () => {
  const { url, ko } = openPage('?ref=Fazier&email=ignore&referrer=ignore&hl=ja&id=ignore');
  tags(url, 'fazier');
  assert.equal(ko.href, site + '/apps/ko/spectrum-meter/?ref=fazier#main');
  assert.ok(!url.href.includes('ignore'));
  tags(openPage(ko.search, page).url, 'fazier');
});

test('known UTM tags win over ref and referring domain', () => {
  const { url, ko } = openPage('?utm_source=peerlist&ref=fazier&utm_medium=social&utm_campaign=spectrum_129',
    'https://www.reddit.com/');
  tags(url, 'peerlist', 'social', 'spectrum_129');
  tags(openPage(ko.search, page).url, 'peerlist', 'social', 'spectrum_129');
  tags(openPage('?ref=fazier&utm_medium=ignore&utm_campaign=ignore').url, 'fazier');
  tags(openPage('', 'https://www.fazier.com/launches/spectrum-meter').url, 'fazier');
  tags(openPage('', 'https://forums.androidcentral.com/threads/example').url, 'androidcentral');
});

test('ordinary visits, unrelated domains and other app links retain their defaults', () => {
  for (const ref of ['', 'https://notfazier.com/', 'https://fazier.com.invalid/', page]) {
    const result = openPage('?ref=unknown&utm_source=someone%40example.org', ref);
    assert.equal(result.url.href, play);
    assert.equal(result.ko.search, '');
  }
  const other = play.replace('com.spectrummeter', 'com.example');
  assert.equal(openPage('?ref=fazier', '', other).url.href, other);
});

test('the website reports a click, not a page view or a right-click, and tolerates a blocked tag', () => {
  const { url, hits, listeners, window } = openPage('?ref=fazier');
  listeners.auxclick({type: 'auxclick', button: 2});
  assert.equal(hits.length, 0);
  listeners.click({type: 'click', button: 0});
  assert.equal(hits.length, 1);
  assert.equal(hits[0][1], 'spectrum_play_click');
  assert.equal(hits[0][2].link_url, url.href);
  listeners.auxclick({type: 'auxclick', button: 1});
  assert.equal(hits.length, 2);
  delete window.gtag;
  listeners.click({type: 'click', button: 0});
});
