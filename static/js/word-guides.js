(() => {
  const session = document.querySelector('.wg-session');
  const verses = Array.from(document.querySelectorAll('.wg-verse'));
  if (!session || !verses.length) return;
  const get = selector => session.querySelector(selector);
  const solution = get('.wg-solution');
  const progress = get('progress');
  const prompt = get('.wg-prompt');
  const reveal = get('[data-action="reveal"]');
  const retry = get('[data-action="retry"]');
  const restart = get('[data-action="restart"]');
  const choices = get('.wg-choices');
  let deck, missed, index;
  function render() {
    const done = index === deck.length;
    solution.hidden = choices.hidden = true;
    reveal.hidden = done;
    retry.hidden = !done || !missed.length;
    restart.hidden = !done;
    progress.max = deck.length;
    progress.value = index;
    get('.wg-count').textContent = done
      ? 'تذكّرت ' + (index - missed.length) + ' من ' + index
      : 'الموضع ' + (index + 1) + ' من ' + deck.length;
    prompt.textContent = done
      ? (missed.length ? 'أعد تسميع المواضع التي احتجت فيها إلى مساعدة.' : 'أتممت الجولة. جرّب التسميع غدًا بترتيب آخر.')
      : deck[index].querySelector('summary').textContent;
  }
  function start(cards) {
    deck = [...cards];
    for (let i = deck.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [deck[i], deck[j]] = [deck[j], deck[i]];
    }
    missed = [];
    index = 0;
    render();
  }
  session.addEventListener('click', e => {
    const action = e.target.dataset.action;
    if (!action) return;
    if (action === 'reveal') {
      if (index === 0 && window.gtag) window.gtag('event', 'word_practice_start');
      solution.replaceChildren(...deck[index].querySelector('.wg-text').cloneNode(true).childNodes);
      solution.hidden = choices.hidden = false;
      reveal.hidden = true;
      choices.querySelector('button').focus({preventScroll:true});
      return;
    }
    if (action === 'restart') start(verses);
    else if (action === 'retry') start(missed);
    else {
      if (action === 'review') missed.push(deck[index]);
      index++;
      if (index === deck.length && window.gtag) window.gtag('event', 'word_practice_complete');
      render();
    }
    (reveal.hidden ? (retry.hidden ? restart : retry) : reveal).focus({preventScroll:true});
    if (session.getBoundingClientRect().top < 80) session.scrollIntoView({block:'center'});
  });
  function showLinkedVerse() {
    const el = document.getElementById(location.hash.slice(1));
    if (el?.matches('.wg-verse')) el.open = true;
  }
  showLinkedVerse();
  window.addEventListener('hashchange', showLinkedVerse);
  document.addEventListener('play', e => {
    if (e.target.matches('.wg-verse audio')) {
      document.querySelectorAll('.wg-verse audio').forEach(a => { if (a !== e.target) a.pause(); });
    }
  }, true);
  start(verses);
  session.hidden = false;
})();
