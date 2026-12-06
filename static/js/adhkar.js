/* الأذكار اليومية (عدّاد لكل ذكر) + السبحة الإلكترونية. كل حاجة بتتحفظ على جهاز الزائر بس، وبتتصفّر كل يوم. */
(function () {
  function today() { var d = new Date(); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); }
  function load(k) { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return null; } }
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function buzz(ms) { try { if (navigator.vibrate) navigator.vibrate(ms); } catch (e) {} }
  function track(name, p) { try { if (window.gtag) gtag('event', name, p || {}); } catch (e) {} }

  // ---------------- صفحة أذكار ----------------
  var bar = document.querySelector('[data-adhkar]');
  if (bar) {
    var slug = bar.dataset.adhkar, KEY = 'adhkar-v1-' + slug, total = +bar.dataset.total;
    var st = load(KEY);
    if (!st || st.day !== today()) st = { day: today(), left: {} };
    var fs = load('adhkar-font') || 1;
    var cards = [].slice.call(document.querySelectorAll('.dk'));
    var finish = document.querySelector('[data-finish]');
    var tracked = false;

    function applyFont() { document.documentElement.style.setProperty('--dk-scale', fs); }
    function paint(card) {
      var id = card.dataset.id, max = +card.dataset.count;
      var left = st.left[id] == null ? max : st.left[id];
      card.querySelector('[data-left]').textContent = left || '✓';
      card.querySelector('[data-lbl]').textContent = left ? (left === max ? 'اضغط للعد' : 'فاضل ' + left) : 'تمّ';
      card.classList.toggle('done', !left);
    }
    function progress() {
      var done = cards.filter(function (c) { return c.classList.contains('done'); }).length;
      bar.querySelector('[data-done]').textContent = done;
      bar.querySelector('.dk-track i').style.width = (100 * done / total) + '%';
      if (finish) finish.classList.toggle('show', done === total);
      if (done === total && !tracked) { tracked = true; track('adhkar_complete', { page: slug }); }
    }
    function tap(card) {
      var id = card.dataset.id, max = +card.dataset.count;
      var left = st.left[id] == null ? max : st.left[id];
      if (!left) return;
      left -= 1; st.left[id] = left; save(KEY, st); paint(card); progress();
      if (!left) {
        buzz(40);
        var next = cards[cards.indexOf(card) + 1];
        while (next && next.classList.contains('done')) next = cards[cards.indexOf(next) + 1];
        if (next) setTimeout(function () { next.scrollIntoView({ behavior: 'smooth', block: 'center' }); }, 250);
      } else buzz(8);
    }
    cards.forEach(function (c) {
      paint(c);
      c.addEventListener('click', function (e) { if (e.target.closest('a')) return; tap(c); });
    });
    progress(); applyFont();
    bar.querySelectorAll('[data-font]').forEach(function (b) {
      b.addEventListener('click', function () { fs = Math.min(1.6, Math.max(.8, Math.round((fs + .1 * b.dataset.font) * 10) / 10)); save('adhkar-font', fs); applyFont(); });
    });
    bar.querySelector('[data-reset]').addEventListener('click', function () {
      st = { day: today(), left: {} }; save(KEY, st); tracked = false; cards.forEach(paint); progress();
      cards[0].scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
  }

  // ---------------- السبحة ----------------
  var tb = document.querySelector('[data-tasbeeh]');
  if (tb) {
    var TK = 'tasbeeh-v1';
    var s = load(TK) || {};
    if (s.day !== today()) { s.day = today(); s.today = 0; }
    s.count = s.count || 0; s.rounds = s.rounds || 0;
    var chips = [].slice.call(tb.querySelectorAll('[data-dhikr]'));
    var show = tb.querySelector('[data-show]'), cnt = tb.querySelector('[data-count]'), goalEl = tb.querySelector('[data-goal]');
    var sel = tb.querySelector('[data-goal-select]'), custom = tb.querySelector('[data-custom]'), vibe = tb.querySelector('[data-vibe]');
    var ring = tb.querySelector('.tb-ring');
    if (!s.dhikr) { s.dhikr = chips[0].dataset.dhikr; s.goal = +chips[0].dataset.target; }
    if (s.vibe === false) vibe.checked = false;

    function render() {
      show.textContent = s.dhikr;
      cnt.textContent = s.count;
      goalEl.textContent = s.goal || '∞';
      sel.value = String(s.goal);
      ring.style.setProperty('--p', s.goal ? Math.min(100, 100 * s.count / s.goal) : 0);
      tb.querySelector('[data-rounds]').textContent = s.rounds;
      tb.querySelector('[data-today]').textContent = s.today;
      chips.forEach(function (c) { c.setAttribute('aria-pressed', String(c.dataset.dhikr === s.dhikr)); });
      save(TK, s);
    }
    function pick(text, goal) { s.dhikr = text; if (goal != null) s.goal = goal; s.count = 0; s.rounds = 0; render(); }
    chips.forEach(function (c) { c.addEventListener('click', function () { custom.value = ''; pick(c.dataset.dhikr, +c.dataset.target); }); });
    custom.addEventListener('change', function () { var v = custom.value.trim(); if (v) pick(v, null); });
    sel.addEventListener('change', function () { s.goal = +sel.value; s.count = 0; render(); });
    vibe.addEventListener('change', function () { s.vibe = vibe.checked; save(TK, s); });
    tb.querySelector('[data-zero]').addEventListener('click', function () { s.count = 0; s.rounds = 0; render(); });
    var first = true;
    tb.querySelector('[data-tap]').addEventListener('click', function () {
      if (s.goal && s.count >= s.goal) s.count = 0;   // الجولة اللي فاتت خلصت: نبدأ جولة جديدة
      s.count += 1; s.today += 1;
      if (s.goal && s.count === s.goal) { s.rounds += 1; if (vibe.checked) buzz([60, 60, 60]); track('tasbeeh_round', { dhikr: s.dhikr }); }
      else if (vibe.checked) buzz(10);
      if (first) { first = false; track('tasbeeh_start'); }
      render();
    });
    render();
  }
})();
