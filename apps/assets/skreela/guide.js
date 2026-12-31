// Keep Skreela referrals across guide and locale changes. Never forward arbitrary query values.
(() => {
  // Browsers can leave a partially visible badge clipped when tabbing across the row.
  const badges = document.querySelector('.sk-cover:is(:lang(en), :lang(ja)) .listing-badges');
  badges?.addEventListener('focusin', ({target}) => {
    if (target.matches(':focus-visible') && badges.scrollWidth > badges.clientWidth) {
      target.scrollIntoView({block: 'nearest', inline: 'nearest'});
    }
  });

  const play = document.querySelector('a.btn[href^="https://play.google.com/store/apps/details?id=com.skreela.app&"]');
  if (!play) return;
  const page = new URL(location.href);
  const sources = new Set(['youtube', 'instagram', 'reddit', 'tiktok']);
  const source = page.searchParams.get('utm_source') || page.searchParams.get('ref');
  if (!play.dataset.aiSource && sources.has(source)) {
    const url = new URL(play.href);
    const tags = new URLSearchParams({
      utm_source: source, utm_medium: 'referral', utm_campaign: 'skreela',
      utm_content: url.searchParams.get('utm_content')
    });
    for (const [key, value] of tags) url.searchParams.set(key, value);
    url.searchParams.set('referrer', tags.toString());
    play.href = url.href;
    for (const link of document.querySelectorAll('a[href^="/apps/"]')) {
      const next = new URL(link.href);
      if (next.origin !== page.origin || next.search ||
          !/^\/apps\/(?:[a-z-]+\/)?skreela\/(?:[a-z-]+\/)?$/.test(next.pathname)) continue;
      next.searchParams.set('ref', source);
      link.href = next.href;
    }
  }
  function report(event) {
    if (event.type === 'auxclick' && event.button !== 1) return;
    window.gtag?.('event', 'skreela_play_click', {
      link_url: play.href, link_domain: 'play.google.com', outbound: true
    });
  }
  play.addEventListener('click', report);
  play.addEventListener('auxclick', report);
})();
