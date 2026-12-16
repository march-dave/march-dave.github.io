// Only loaded by the Spectrum Meter guides. Never forward arbitrary query or referrer data.
(() => {
  const button = document.querySelector('.product a.btn.primary');
  if (!button) return;
  const play = new URL(button.href);
  if (play.origin !== 'https://play.google.com' || play.pathname !== '/store/apps/details' ||
      play.searchParams.get('id') !== 'com.spectrummeter') return;

  // Use the same public names for tagged links and untagged referrals.
  const channels = {
    fazier: 'fazier.com',
    peerlist: 'peerlist.io',
    androidcentral: 'forums.androidcentral.com',
    ideavalu: 'ideavalu.com',
    devto: 'dev.to',
    producthunt: 'producthunt.com',
    reddit: 'reddit.com',
    youtube: 'youtube.com',
    appbrain: 'appbrain.com',
    smartdroid: 'smartdroid.de',
    frandroid: 'frandroid.com',
    mobiletime: 'mobiletime.com.br',
    xataka: 'xataka.com.mx',
  };
  const incoming = new URLSearchParams(location.search);
  const selected = (key, choices) => {
    const value = incoming.get(key)?.toLowerCase();
    return choices.includes(value) ? value : null;
  };
  const host = document.referrer ? new URL(document.referrer).hostname : '';
  const names = Object.keys(channels);
  const tagged = selected('utm_source', names) || selected('ref', names);
  const source = tagged ||
    names.find(name => host === channels[name] || host.endsWith('.' + channels[name]));

  if (source && !button.dataset?.aiSource) {
    const medium = tagged && selected('utm_medium', ['referral', 'social', 'email', 'video']);
    const campaign = tagged && selected('utm_campaign', ['spectrum_129', 'spectrum_202612']);
    const tags = new URLSearchParams({
      utm_source: source,
      utm_medium: medium || 'referral',
      utm_campaign: campaign || play.searchParams.get('utm_campaign'),
    });
    // Play Console reads the top-level tags. Install Referrer gets one encoded copy.
    for (const [key, value] of tags) play.searchParams.set(key, value);
    play.searchParams.set('referrer', tags.toString());
    button.href = play.href;

    for (const link of document.querySelectorAll('.languages a[hreflang]')) {
      const locale = new URL(link.href);
      if (locale.origin !== location.origin || !locale.pathname.endsWith('/spectrum-meter/')) continue;
      locale.searchParams.set('ref', source);
      if (medium) locale.searchParams.set('utm_medium', medium);
      if (campaign) locale.searchParams.set('utm_campaign', campaign);
      link.href = locale.href;
    }
  }

  // The existing website GA4 property can group these clicks by Link URL.
  function reportClick(event) {
    if (event.type === 'auxclick' && event.button !== 1) return;
    window.gtag?.('event', 'spectrum_play_click', {
      link_url: play.href,
      link_domain: play.hostname,
      outbound: true,
    });
  }
  button.addEventListener('click', reportClick);
  button.addEventListener('auxclick', reportClick);
})();
