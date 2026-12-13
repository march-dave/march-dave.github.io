const search = document.querySelector('#search');
if (search) {
  const cards = [...document.querySelectorAll('#catalog article')];
  const tabs = [...document.querySelectorAll('button[data-category]')];
  const result = document.getElementById('results');
  const empty = document.getElementById('empty');
  const normalize = s => s.toLowerCase().normalize('NFKC').replace(/[\s-]+/g,'');
  function update(category) {
    if (category) for (const tab of tabs) tab.setAttribute('aria-pressed',String(tab.dataset.category===category));
    const active = tabs.find(t => t.getAttribute('aria-pressed')==='true').dataset.category;
    let found = 0;
    for (const card of cards) {
      const match = (active==='all'||card.dataset.group===active) &&
        normalize(card.dataset.keywords+' '+card.textContent).includes(normalize(search.value));
      card.hidden = !match;
      if (match) found++;
    }
    empty.hidden = !!found;
    result.textContent=String(found);
  }
  for (const tab of tabs) tab.addEventListener('click',()=>update(tab.dataset.category));
  search.addEventListener('input',()=>update());
  empty.querySelector('button').addEventListener('click',()=>{search.value=''; update('all');search.focus()});
  window.addEventListener('pageshow',()=>update());
  document.querySelector('.controls').hidden=false;
}
const dialog=document.querySelector('dialog');
if (dialog) {
  const images = [...document.querySelectorAll('.zoom')];
  let current=0;
  function render(i) {
    current=(i+images.length)%images.length;
    const thumb=images[current].querySelector('img');
    dialog.querySelector('img').src=thumb.src;
    dialog.querySelector('img').alt=thumb.alt;
    dialog.querySelector('output').textContent=(current+1)+' / '+images.length;
  }
  images.forEach((a,i)=>a.addEventListener('click',e=>{
    if (e.metaKey||e.ctrlKey||e.shiftKey||!dialog.showModal) return;
    e.preventDefault(); render(i); dialog.showModal()
  }));
  dialog.querySelector('.prev').onclick=()=>render(current-1);
  dialog.querySelector('.next').onclick=()=>render(current+1);
  dialog.querySelector('.close').onclick=()=>dialog.close();
  dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
  dialog.addEventListener('keydown',e=>{if(e.key==='ArrowLeft')render(current-1); if(e.key==='ArrowRight')render(current+1)});
}
function showAnswer(){
  const item=document.getElementById(location.hash.slice(1));
  if (item?.tagName==='DETAILS') item.open=true;
}
window.addEventListener('hashchange',showAnswer);
showAnswer();

// Same -100 … -40 dBm normalization as BLE Finder's rssiToPercent.
// This demonstration has no access to the Bluetooth radio.
const slider = document.getElementById('rssiInput');
if (slider) {
  const meter = document.querySelector('.meter');
  const reading = document.getElementById('dbm');
  function refreshSignal() {
    const db = Number(slider.value);
    const score = Math.round((db+100) * 100/60);
    reading.textContent = db+' dBm';
    meter.style.setProperty('--score', score+'%');
    meter.querySelector('b').textContent=score;
    const text = document.documentElement.lang==='ko' ? '100점 만점에 '+score+'점' : score+' / 100';
    slider.setAttribute('aria-valuetext',reading.textContent+', '+text);
  }
  slider.addEventListener('input',refreshSignal);
  refreshSignal();
}
const languages=document.querySelector('.languages');
if (languages) {
  function keepSection() {
    const id=location.hash.slice(1);
    const section=document.getElementById(id);
    const hash=section && !section.closest('[data-locale-only]') ? id : '';
    for (const link of languages.querySelectorAll('a')) link.hash=hash;
  }
  keepSection();
  window.addEventListener('hashchange',keepSection);
  document.addEventListener('click',e=>{
    if (!languages.contains(e.target) || e.target.closest('a')) languages.open=false;
  });
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape' && languages.open) {
      languages.open=false;
      languages.querySelector('summary').focus();
    }
  });
}

// Always retain native names as a no-JS fallback.
if (typeof Intl.DisplayNames === 'function' && document.querySelector('[data-language]')) {
  const locale = document.documentElement.lang;
  const names = new Intl.DisplayNames([locale], {type:'language'});
  for (const label of document.querySelectorAll('[data-language]')) {
    const name = names.of(label.dataset.language);
    if (name) {
      label.textContent = name;
      label.lang = locale;
    }
  }
}
