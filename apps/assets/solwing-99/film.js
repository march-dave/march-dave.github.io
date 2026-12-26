(() => {
  const film = document.getElementById('film');
  const title = film.querySelector('#film-title');
  const poster = film.querySelector('.film-poster');

  // Only the original English-page link for Polish needs an override.
  if (film.dataset.plVideo && new URLSearchParams(location.search).get('film') === 'pl') {
    title.lang = 'pl';
    title.textContent = film.dataset.plTitle;
    poster.querySelector('img').src = film.dataset.plPoster;
    poster.href = 'https://www.youtube.com/watch?v=' + film.dataset.plVideo;
    film.querySelector('.film-youtube').href = poster.href;
  }

  // Load the player only after a visitor presses play.
  poster.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const id = new URL(poster.href).searchParams.get('v');
    const frame = document.createElement('iframe');
    frame.title = title.textContent;
    frame.lang = title.lang;
    frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    frame.allowFullscreen = true;
    frame.referrerPolicy = 'strict-origin-when-cross-origin';
    frame.src = 'https://www.youtube-nocookie.com/embed/' + id +
      '?autoplay=1&playsinline=1&hl=' + document.documentElement.lang;
    poster.replaceWith(frame);
    frame.focus({preventScroll:true});
  });
})();
