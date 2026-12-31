// No radio access, location prompt, network call or saved answers.
(() => {
  // Some browsers leave a partially visible badge clipped on Tab.
  document.querySelector('.hero > .listing-badges')?.addEventListener('focusin', ({target}) => {
    if (target.matches('a:focus-visible')) target.scrollIntoView({block: 'nearest', inline: 'nearest'});
  });

  const panel = document.getElementById('check');
  if (!panel) {
    const link = document.querySelector('[data-ble-check]');
    if (link) link.hidden = false;
    return;
  }
  const form = panel.querySelector('form');
  const result = panel.querySelector('.check-result');
  const link = result.querySelector('a');
  const device = form.querySelector('#check-device');
  const power = form.querySelector('#check-power');
  const near = form.querySelector('#check-near');
  const lid = form.querySelector('#check-case');
  const topics = new Map([
    ['Galaxy Buds', 'galaxy-buds'], ['AirPods', 'airpods-android'],
    ['earbud', 'one-earbud'], ['watch', 'smartwatch'], ['other', 'free-scanner']
  ]);

  function sync() {
    const earbuds = ['Galaxy Buds', 'AirPods', 'earbud'].includes(device.value);
    lid.disabled = !earbuds;
    lid.parentElement.hidden = !earbuds;
    if (!earbuds) lid.value = '';
    result.hidden = true;
  }

  function recommendation() {
    if (power.value === 'no') return 'off';
    if (near.value === 'no') return 'away';
    if (!lid.disabled && lid.value === 'yes') return 'closed';
    if (near.value === 'unsure' || power.value === 'unsure' || lid.value === 'unsure') return 'maybe';
    return 'ready';
  }

  form.addEventListener('change', sync);
  form.addEventListener('submit', event => {
    event.preventDefault();
    const advice = recommendation();
    for (const item of result.querySelectorAll('[data-outcome]')) {
      item.hidden = item.dataset.outcome !== advice;
    }
    const topic = document.querySelector('[data-topic="' + topics.get(device.value) + '"]');
    link.href = topic.href;
    link.textContent = topic.textContent.trim();
    result.hidden = false;
    result.focus();
  });
  // Reset fires before the native form values have changed.
  form.addEventListener('reset', () => {
    // site.js replaces each select with a combobox; the select is then hidden.
    setTimeout(() => { sync(); (form.querySelector('[role=combobox]') || device).focus(); }, 0);
  });
  sync();
  panel.hidden = false;
  document.querySelector('.ble-jump').hidden = false;
})();
