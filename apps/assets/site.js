const search = document.querySelector('#search');
if (search) {
  const cards = [...document.querySelectorAll('#catalog article')];
  const tabs = [...document.querySelectorAll('button[data-category]')];
  const result = document.getElementById('results');
  const empty = document.getElementById('empty');
  // Case, spaces, hiragana or katakana and similar letters make no difference. Korean syllables
  // are compared letter by letter, so that the first keys already lead to the app.
  const similar = {đ:'d', ı:'i', ß:'ss', ى:'ي', ی:'ي', ک:'ك', ة:'ه', '\u0901':'\u0902'};
  const vowels = 'ㅏ ㅐ ㅑ ㅒ ㅓ ㅔ ㅕ ㅖ ㅗ ㅗㅏ ㅗㅐ ㅗㅣ ㅛ ㅜ ㅜㅓ ㅜㅔ ㅜㅣ ㅠ ㅡ ㅡㅣ ㅣ'.split(' ');
  const finals = 'ㄱ ㄲ ㄱㅅ ㄴ ㄴㅈ ㄴㅎ ㄷ ㄹ ㄹㄱ ㄹㅁ ㄹㅂ ㄹㅅ ㄹㅌ ㄹㅍ ㄹㅎ ㅁ ㅂ ㅂㅅ ㅅ ㅆ ㅇ ㅈ ㅊ ㅋ ㅌ ㅍ ㅎ'.split(' ');
  const letters = s => s.toLowerCase().normalize('NFKD')
    .replace(/[ぁ-ゖ]/g,c=>String.fromCharCode(c.charCodeAt(0)+96))
    .replace(/[\u1161-\u1175]/g,c=>vowels[c.charCodeAt(0)-0x1161])
    .replace(/[\u11a8-\u11c2]/g,c=>finals[c.charCodeAt(0)-0x11a8])
    .normalize('NFKD').replace(/[^\p{L}\p{M}\p{N}]+/gu,' ');
  const join = s => letters(s).replace(/ /g,'');
  const plain = s => s.replace(/[\u0300-\u036f\u064b-\u065f\u093c]/g,'')
    .replace(/[đıßىیکة\u0901]/g,c=>similar[c]);
  // Each text with and without spaces ("wi-fi" is also "wifi"), then the same without accents.
  const texts = cards.map(card=>{
    const text = card.dataset.keywords+'\n'+card.textContent;
    const all = letters(' '+text+' ')+text.split(/[,\n]/).map(join).join(' ')+' ';
    return all+plain(all);
  });
  // Short words count at the start of a word only, so "ram" does not find "tram".
  const short = /^(([\p{Script=Latin}\p{Script=Cyrillic}\d]\p{M}*){1,3}|\p{Script=Arabic}{1,2})$/u;
  function find(word,atStart=short.test(word)) {
    return texts.map(text=>text.includes(atStart ? ' '+word : word));
  }
  const splitter = Intl.Segmenter && new Intl.Segmenter(document.documentElement.lang,{granularity:'word'});
  // Which apps have a word? Look for it with its accents, without them, without the last letter
  // ("euros"), and Korean or kana words down to half ("라디오앱", "ラジオアプリ"). Then split it:
  // Chinese, Japanese and Thai have no spaces between words.
  function look(typed) {
    const word = plain(join(typed));
    let hits = find(join(typed));
    if (!hits.includes(true)) hits = find(word);
    const least = Math.max(4,/[\u1100-\u1175ァ-ヶ]/.test(word) ? word.length/2 : word.length-1);
    for (let end=word.length-1; end>=least && !hits.includes(true); end--) hits = find(word.slice(0,end),true);
    if (hits.includes(true) || !splitter) return [hits];
    return Array.from(splitter.segment(typed),part=>plain(join(part.segment)))
      .filter(Boolean).map(part=>find(part));
  }
  // The apps that have every word, or else those with the rarest words:
  // a word such as "for" or "app" fits many apps and says little.
  function matches() {
    const words = search.value.split(/[\s'’]+/).filter(join).flatMap(look);
    const every = cards.map((_,i)=>words.every(hits=>hits[i]));
    if (every.includes(true)) return every;
    const scores = cards.map(()=>0);
    for (const hits of words) {
      const count = hits.filter(Boolean).length;
      if (count<=cards.length/5) hits.forEach((hit,i)=>{if (hit) scores[i]+=1/count;});
    }
    const best = Math.max(...scores);
    return scores.map(score=>score>0 && score>=best/2);
  }
  function update(category) {
    if (category) for (const tab of tabs) tab.setAttribute('aria-pressed',String(tab.dataset.category===category));
    const active = tabs.find(t => t.getAttribute('aria-pressed')==='true').dataset.category;
    const fits = matches();
    let found = 0;
    cards.forEach((card,i)=>{
      const match = (active==='all'||card.dataset.group===active) && fits[i];
      card.hidden = !match;
      if (match) found++;
    });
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
  const preview = new Image();
  let current=0;
  function render(i) {
    current=(i+images.length)%images.length;
    const thumb=images[current].querySelector('img');
    preview.alt=thumb.alt;
    preview.src=thumb.src;
    if (!preview.isConnected) dialog.querySelector('.close').after(preview);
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

// Forms: list a select's choices in the site's style instead of the system menu.
// The hidden select keeps the value and stays the fallback if this script does not run.
function styleSelect(select) {
  const label=select.labels[0];
  label.id ||= select.id+'Label';
  const choices=[...select.options].filter(option=>option.value);
  const placeholder=select.options[0].text;
  const combo=document.createElement('div');
  const list=document.createElement('ul');
  const error=document.createElement('p');
  combo.className='select-button';
  combo.tabIndex=0;
  for (const [key,value] of Object.entries({role:'combobox','aria-haspopup':'listbox','aria-expanded':'false','aria-controls':select.id+'List','aria-labelledby':label.id}))
    combo.setAttribute(key,value);
  if (select.required) combo.setAttribute('aria-required','true');
  list.id=select.id+'List';
  list.className='select-list';
  list.setAttribute('role','listbox');
  list.setAttribute('aria-labelledby',label.id);
  list.hidden=true;
  error.id=select.id+'Error';
  error.className='select-error';
  error.hidden=true;
  const items=choices.map((choice,i)=>{
    const item=document.createElement('li');
    item.id=select.id+'Option'+i;
    item.setAttribute('role','option');
    item.textContent=choice.text;
    return item;
  });
  list.append(...items);
  select.hidden=true;
  select.tabIndex=-1;
  select.after(combo,list,error);

  let active=0, typed='', typing;
  function show() {
    combo.textContent=select.value ? select.selectedOptions[0].text : placeholder;
    combo.classList.toggle('empty',!select.value);
    items.forEach((item,i)=>item.setAttribute('aria-selected',String(choices[i].selected)));
    if (select.value) combo.removeAttribute('aria-invalid');
  }
  function highlight(i,scroll=true) {
    active=Math.max(0,Math.min(items.length-1,i));
    items.forEach((item,n)=>item.classList.toggle('active',n===active));
    combo.setAttribute('aria-activedescendant',items[active].id);
    if (scroll) items[active].scrollIntoView({block:'nearest'});
  }
  function explain(message) {
    error.textContent=message;
    error.hidden=!message;
    if (message) combo.setAttribute('aria-describedby',error.id);
    else combo.removeAttribute('aria-describedby');
  }
  function open() {
    if (!list.hidden) return;
    explain('');
    list.hidden=false;
    combo.setAttribute('aria-expanded','true');
    highlight(Math.max(0,choices.findIndex(choice=>choice.selected)));
    list.scrollIntoView({block:'nearest'});
  }
  function close() {
    list.hidden=true;
    combo.setAttribute('aria-expanded','false');
    combo.removeAttribute('aria-activedescendant');
  }
  function choose(i) {
    choices[i].selected=true;
    select.dispatchEvent(new Event('change',{bubbles:true}));
    show();
    close();
  }

  combo.addEventListener('click',()=>list.hidden ? open() : close());
  combo.addEventListener('blur',()=>{close();explain('');});
  // Touch browsers may not focus the combobox, so a tap elsewhere closes it too.
  document.addEventListener('click',e=>{
    if (!combo.contains(e.target) && !list.contains(e.target)) close();
  });
  label.addEventListener('click',e=>{e.preventDefault();combo.focus();});
  // Keep focus on the combobox while choosing with a pointer.
  list.addEventListener('mousedown',e=>e.preventDefault());
  list.addEventListener('click',e=>{
    const item=e.target.closest('[role=option]');
    if (item) {choose(items.indexOf(item));combo.focus();}
  });
  list.addEventListener('mousemove',e=>{
    const item=e.target.closest('[role=option]');
    if (item && items.indexOf(item)!==active) highlight(items.indexOf(item),false);
  });
  combo.addEventListener('keydown',e=>{
    const closed=list.hidden;
    if (e.key==='ArrowDown') closed ? open() : highlight(active+1);
    else if (e.key==='ArrowUp') closed ? open() : highlight(active-1);
    else if (e.key==='Home' || e.key==='End') {open();highlight(e.key==='Home' ? 0 : items.length-1);}
    else if (e.key==='Enter' || e.key===' ') closed ? open() : choose(active);
    else if (e.key==='Escape' && !closed) close();
    else if (e.key.length===1 && !e.ctrlKey && !e.metaKey && !e.altKey) {
      // Type the first letters of a choice to jump to it.
      clearTimeout(typing);
      typing=setTimeout(()=>typed='',700);
      typed+=e.key.toLocaleLowerCase();
      // Pressing the same letter again moves to the next choice with that letter.
      const repeated=[...typed].every(letter=>letter===typed[0]);
      const query=repeated ? typed[0] : typed;
      open();
      const start=repeated ? active+1 : active;
      const match=items.map((_,n)=>(n+start)%items.length)
        .find(n=>items[n].textContent.toLocaleLowerCase().startsWith(query));
      if (match!==undefined) highlight(match);
    }
    else return;
    e.preventDefault();
  });
  // The browser cannot point its own message at a hidden select. As it would,
  // only the first unanswered field takes focus and shows the browser's wording.
  select.addEventListener('invalid',e=>{
    e.preventDefault();
    combo.setAttribute('aria-invalid','true');
    if (select.form.querySelector(':invalid')===select) {
      close();
      combo.focus();
      explain(select.validationMessage);
    }
  });
  // Another field's answer, or a reset, can change this select without an event of its own.
  select.form.addEventListener('change',()=>setTimeout(show));
  select.form.addEventListener('reset',()=>setTimeout(()=>{
    combo.removeAttribute('aria-invalid');
    explain('');
    show();
  }));
  window.addEventListener('pageshow',show);
  show();
}
document.querySelectorAll('.select-field select').forEach(styleSelect);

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
