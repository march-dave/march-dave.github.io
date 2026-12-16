// Only an allowlisted service name travels between pages, never the incoming
// query string, full referrer, a conversation ID or a visitor identifier.
(() => {
  const {app, page, packageId} = document.currentScript.dataset;
  const services = new Map([
    ['chatgpt.com', 'chatgpt.com'], ['chat.openai.com', 'chatgpt.com'],
    ['gemini.google.com', 'gemini.google.com'], ['perplexity.ai', 'perplexity.ai'],
    ['copilot.microsoft.com', 'copilot.microsoft.com'], ['claude.ai', 'claude.ai']
  ]);
  const tags = new Map([...services,
    ['chatgpt', 'chatgpt.com'], ['gemini', 'gemini.google.com'],
    ['perplexity', 'perplexity.ai'], ['copilot', 'copilot.microsoft.com'],
    ['claude', 'claude.ai']
  ]);
  const query = new URLSearchParams(location.search);
  let referrer;
  if (document.referrer) {
    try { referrer = new URL(document.referrer); } catch { /* no usable host */ }
  }
  const internal = referrer?.origin === location.origin;
  function identify() {
    // Keep non-AI campaigns (including Spectrum Meter's ?ref=fazier) intact.
    for (const key of ['utm_source','ref']) {
      const value = query.get(key);
      if (value) return [tags.get(value.toLowerCase()), key];
    }
    if (internal) return [services.get(query.get('ai_ref')), 'internal'];
    if (referrer?.protocol === 'https:') {
      for (const [domain, service] of services) {
        const host = referrer.hostname;
        if (host === domain || host.endsWith('.' + domain)) return [service, 'referrer'];
      }
    }
    return [];
  }
  const [source, method] = identify();
  if (!source) return;

  // Decorate only generated navigation. Preserve fragment-only jumps and
  // leave policies, screenshots, contact links and third parties untouched.
  for (const link of document.querySelectorAll('a[href^="/"]')) {
    const url = new URL(link.href);
    if (url.origin !== location.origin || !url.pathname.endsWith('/') ||
        url.pathname.endsWith('/privacy/') || url.search) continue;
    if (url.pathname === location.pathname && url.hash) {
      link.href = url.hash;
      continue;
    }
    url.searchParams.set('ai_ref', source);
    link.href = url.href;
  }

  const section = page === 'home' || page === 'catalog' ? page : app;
  const canonical = document.querySelector('link[rel="canonical"]').href;
  function report(name, group, extra = {}) {
    // The browser game keeps its original no-Analytics setup.
    if (page === 'game') return;
    window.gtag?.('event', name, {
      content_group: source + ' / ' + group,
      ai_source: source, ai_method: method, site_section: group,
      site_language: document.documentElement.lang, guide_page: page,
      page_location: canonical,
      page_referrer: method === 'referrer' ? referrer.origin + '/' : '',
      ...extra
    });
  }
  const navigation = window.performance?.getEntriesByType?.('navigation')[0]?.type;
  const fresh = !navigation || navigation === 'navigate';
  if (fresh && !internal) report('ai_landing', section);
  if (fresh && section === app) report('ai_app_view', app);
  if (!packageId) return;

  for (const button of document.querySelectorAll('a[href^="https://play.google.com/store/apps/details?"]')) {
    const play = new URL(button.href);
    if (play.searchParams.get('id') !== packageId) continue;
    const campaign = new URLSearchParams({
      utm_source: source,
      utm_medium: 'referral',
      utm_campaign: app,
      utm_content: 'web-' + page
    });
    for (const [key, value] of campaign) play.searchParams.set(key, value);
    play.searchParams.set('referrer', campaign.toString());
    button.href = play.href;
    button.dataset.aiSource = source;
    function click(event) {
      if (event.type === 'auxclick' && event.button !== 1) return;
      report('ai_play_click', app, {
        link_url: play.href, link_domain: play.hostname, outbound: true
      });
    }
    button.addEventListener('click', click);
    button.addEventListener('auxclick', click);
  }
})();
