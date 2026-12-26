(() => {
  const film = document.getElementById('film');
  const title = film.querySelector('#film-title');
  const initialLanguage = title.lang;
  const screen = film.querySelector('.film-screen');
  const poster = film.querySelector('.film-poster');
  const direct = film.querySelector('.film-youtube');
  const options = film.querySelector('.film-options');
  const links = [...options.querySelectorAll('a')];

  // Keep the site's language and the film's audio language independent.
  const picker = document.createElement('select');
  picker.setAttribute('aria-labelledby', 'film-label');
  for (const link of links) {
    const option = new Option(link.textContent, link.lang);
    option.lang = link.lang;
    option.selected = link.lang === title.lang;
    picker.add(option);
  }
  options.replaceChildren(picker);

  function play() {
    const id = new URL(direct.href).searchParams.get('v');
    const frame = document.createElement('iframe');
    frame.title = title.textContent;
    frame.lang = title.lang;
    frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    frame.allowFullscreen = true;
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    frame.src = 'https://www.youtube-nocookie.com/embed/' + id +
      '?autoplay=1&playsinline=1&hl=' + document.documentElement.lang;
    screen.replaceChildren(frame);
    return frame;
  }

  // Don't load a third-party player until the visitor presses play.
  poster.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    play().focus({preventScroll:true});
  });

  function selectFilm(link) {
    picker.value = link.lang;
    title.lang = link.lang;
    title.textContent = link.dataset.title;
    direct.href = link.href;
    if (screen.contains(poster)) {
      poster.href = link.href;
      poster.querySelector('img').src = link.dataset.poster;
    } else {
      play();
    }
  }

  // A shared URL can open any version, including Polish, which has no catalog locale.
  const requested = new URL(location.href).searchParams.get('film');
  const match = links.find(link => link.lang === requested);
  if (match) selectFilm(match);

  picker.addEventListener('change', () => {
    selectFilm(links[picker.selectedIndex]);
    const url = new URL(location.href);
    if (picker.value === initialLanguage) url.searchParams.delete('film');
    else url.searchParams.set('film', picker.value);
    url.hash = 'film';
    history.replaceState(history.state, '', url);
  });
})();
