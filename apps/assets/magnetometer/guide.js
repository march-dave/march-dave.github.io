(() => {
  const slider = document.getElementById('angle');
  if (slider) {
    const byId = id => document.getElementById(id);
    const format = new Intl.NumberFormat(document.documentElement.lang, {maximumFractionDigits: 1});
    // The angle is between magnetic field vectors, not a compass bearing.
    // Both vectors have magnitude 50 µT. The chord is their vector difference.
    function draw() {
      const angle = Number(slider.value);
      const radians = angle * Math.PI / 180;
      const x = 150 + 130 * Math.cos(radians);
      const y = 144 - 130 * Math.sin(radians);
      for (const line of [byId('vector'), byId('change')]) {
        line.setAttribute('x2', x);
        line.setAttribute('y2', y);
      }
      byId('end').setAttribute('cx', x);
      byId('end').setAttribute('cy', y);
      byId('degrees').textContent = format.format(angle) + '°';
      byId('difference').textContent = format.format(100 * Math.sin(radians / 2)) + ' µT';
    }
    draw();
    slider.addEventListener('input', draw);
    byId('example').hidden = false;
  }
  const play = document.querySelector('a.btn[href^="https://play.google.com/store/apps/details?id=com.magnetometerpro&"]');
  if (!play) return;
  function report(event) {
    if (event.type === 'auxclick' && event.button !== 1) return;
    window.gtag?.('event', 'magnetometer_play_click', {
      link_url: play.href, link_domain: 'play.google.com', outbound: true
    });
  }
  play.addEventListener('click', report);
  play.addEventListener('auxclick', report);
})();
