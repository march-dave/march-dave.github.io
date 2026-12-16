// Use a short list of public sources. Never copy arbitrary query strings or referrer URLs.
(() => {
  const button = document.querySelector('a.btn[href^="https://play.google.com/store/apps/details?"]');
  if (!button) return;
  const play = new URL(button.href);
  if (play.origin !== 'https://play.google.com' || play.pathname !== '/store/apps/details' ||
      play.searchParams.get('id') !== 'com.blefinder') return;
  function report(event) {
    if (event.type === 'auxclick' && event.button !== 1) return;
    window.gtag?.('event', 'ble_play_click', {
      link_url: button.href, link_domain: play.hostname, outbound: true
    });
  }
  button.addEventListener('click', report);
  button.addEventListener('auxclick', report);
  if (button.dataset?.aiSource) return;

  const sources = new Map([
    ['chatgpt.com', 'chatgpt.com'], ['chat.openai.com', 'chatgpt.com'],
    ['mangomarket.ai.kr', 'mangomarket'], ['youtube.com', 'youtube'],
    ['reddit.com', 'reddit'], ['perplexity.ai', 'perplexity.ai'],
    ['gemini.google.com', 'gemini.google.com'], ['claude.ai', 'claude.ai']
  ]);
  const allowed = new Set(sources.values());
  const params = new URLSearchParams(location.search);
  function sourceName(value) {
    const name = (value || '').toLowerCase();
    if (name === 'chatgpt') return 'chatgpt.com';
    return allowed.has(name) ? name : sources.get(name);
  }
  function domainSource() {
    if (!document.referrer) return;
    const url = new URL(document.referrer);
    if (url.protocol !== 'https:') return;
    for (const [host, name] of sources) {
      if (url.hostname === host || url.hostname.endsWith('.' + host)) return name;
    }
  }
  const source = sourceName(params.get('utm_source')) || sourceName(params.get('ref')) || domainSource();
  const slug = location.pathname.replace(/index\.html$/, '').split('/ble-finder/')[1];
  const article = document.querySelector('.ble-article');
  const context = article && /^[a-z-]+\/$/.test(slug) ? slug.slice(0, -1) :
    (slug === undefined ? 'catalog' : 'overview');
  const tags = new URLSearchParams({
    utm_source: source || 'diamond_dave',
    utm_medium: 'referral',
    utm_campaign: 'ble-finder',
    utm_content: 'web-' + context
  });
  for (const [key, value] of tags) play.searchParams.set(key, value);
  play.searchParams.set('referrer', tags.toString());
  button.href = play.href;

  // Preserve just the source between local guides, the catalog and the language menu.
  if (source) {
    for (const a of document.querySelectorAll('a[href]')) {
      const url = new URL(a.href);
      if (url.origin !== location.origin || !url.pathname.startsWith('/apps/')) continue;
      if (!url.pathname.includes('/ble-finder/') && !a.matches('.languages a[hreflang]')) continue;
      if (url.pathname === location.pathname && url.hash) continue;
      url.searchParams.set('ref', source);
      a.href = url.href;
    }
  }
})();
