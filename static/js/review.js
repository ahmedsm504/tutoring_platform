/* «راجع إيه النهارده؟»: تكرار متباعد على مقاطع المحفوظ.
   السور المحفوظة من متابعة الحفظ (hifz-tracker-v1: {رقم السورة: {r: آخر مراجعة}})،
   وحالة كل مقطع هنا (hifz-review-v1: {u: {id: {r, b}}, budget, streak, last}). */
(function () {
  var UNITS = JSON.parse(document.getElementById('rv-units').textContent);
  var GAPS = [1, 2, 4, 7, 15, 30];
  var TK = 'hifz-tracker-v1', RK = 'hifz-review-v1';
  function load(k, d) { try { return JSON.parse(localStorage.getItem(k) || 'null') || d; } catch (e) { return d; } }
  function save(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  function pad(n) { return ('0' + n).slice(-2); }
  function iso(d) { return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); }
  var TODAY = iso(new Date());
  function days(a) { return Math.round((new Date(TODAY) - new Date(a)) / 864e5); }
  function track(n, p) { try { if (window.gtag) gtag('event', n, p || {}); } catch (e) {} }

  var tracker = load(TK, {}), st = load(RK, {});
  st.u = st.u || {}; st.budget = st.budget || 5; st.extra = st.extraDay === TODAY ? (st.extra || 0) : 0;
  var list = document.querySelector('[data-list]'), budgetSel = document.getElementById('rv-budget');
  budgetSel.value = String(st.budget);

  function mine() { return UNITS.filter(function (u) { return tracker[u.s]; }); }
  function init() {
    // أي مقطع من سورة محفوظة ملوش حالة: آخر مراجعة = يوم ما اتعلّمت السورة في متابعة الحفظ
    var ch = false;
    mine().forEach(function (u) { if (!st.u[u.id]) { st.u[u.id] = { r: tracker[u.s].r || TODAY, b: 0, init: 1 }; ch = true; } });
    if (ch) save(RK, st);
  }
  function state(u) { return st.u[u.id] || { r: TODAY, b: 0, init: 1 }; }
  function overdue(u) { var s = state(u); return days(s.r) / GAPS[s.b]; }
  function isDue(u) { var s = state(u); return days(s.r) >= GAPS[s.b]; }
  function reviewedToday(u) { var s = st.u[u.id]; return s && s.r === TODAY && !s.init; }

  function plan() {
    // ورد النهارده = اللي اتراجع النهارده + المستحق مرتب بالأكثر تأخيرًا لحد ما نوصل للصفحات المطلوبة
    var all = mine(), done = all.filter(reviewedToday), used = 0;
    done.forEach(function (u) { used += u.pages; });
    var due = all.filter(function (u) { return !reviewedToday(u) && isDue(u); })
      .sort(function (a, b) { return overdue(b) - overdue(a) || state(a).b - state(b).b || a.s - b.s; });
    var pick = [], budget = st.budget + st.extra;
    due.forEach(function (u) { if (used < budget || (!pick.length && !done.length)) { pick.push(u); used += u.pages; } });
    return { all: all, done: done, todo: pick, dueCount: due.length };
  }

  function fmtPages(p) { return p < 1 ? 'أقل من صفحة' : p === 1 ? 'صفحة واحدة' : p === 2 ? 'صفحتين' : (p % 1 ? 'حوالي ' + Math.round(p) : p) + ' صفحات'; }
  function lastTxt(u) {
    var s = state(u), k = days(s.r);
    if (s.init) return k <= 0 ? 'اتعلّمت محفوظة النهارده' : 'آخر مراجعة من ' + k + ' يوم';
    return k <= 0 ? 'اتراجعت النهارده' : k === 1 ? 'آخر مراجعة امبارح' : 'آخر مراجعة من ' + k + ' يوم';
  }

  function item(u, done) {
    var li = document.createElement('li');
    li.className = 'rv-item' + (done ? ' done' : '');
    var title = 'سورة ' + u.name + (u.label ? ': ' + u.label : '');
    li.innerHTML = '<h3></h3><p class="m"></p><div class="rv-links"><a>📖 اقرأ واسمع</a><a>🎙️ سمّع بصوتك</a></div>' +
      (done ? '<p class="m" style="margin:0;color:var(--green);font-weight:700;">✓ راجعتها النهارده</p>' :
        '<div class="rv-rate"><button type="button" data-r="2">😀 حافظها كويس</button><button type="button" data-r="1">🙂 فيها أخطاء</button><button type="button" data-r="0">😟 نسيت كتير</button></div>');
    li.querySelector('h3').textContent = title;
    li.querySelector('.m').textContent = fmtPages(u.pages) + ' · ' + lastTxt(u);
    var a = li.querySelectorAll('.rv-links a');
    a[0].href = '/quran/' + u.s + '/#a' + u.from;
    a[1].href = '/quran/tasmee/?s=' + u.s;
    li.querySelectorAll('[data-r]').forEach(function (b) {
      b.addEventListener('click', function () { rate(u, +b.dataset.r); });
    });
    return li;
  }

  function rate(u, r) {
    var s = state(u), b = s.b;
    b = r === 2 ? Math.min(GAPS.length - 1, b + 1) : r === 1 ? b : 0;
    st.u[u.id] = { r: TODAY, b: b };
    // آخر مراجعة للسورة في متابعة الحفظ كمان
    if (tracker[u.s]) { tracker[u.s].r = TODAY; save(TK, tracker); }
    save(RK, st); track('review_rate', { r: r });
    render();
  }

  function render() {
    init();
    var p = plan();
    document.querySelector('[data-empty]').hidden = p.all.length > 0;
    document.querySelector('[data-title]').hidden = !p.all.length;
    list.innerHTML = '';
    p.todo.forEach(function (u) { list.appendChild(item(u, false)); });
    p.done.forEach(function (u) { list.appendChild(item(u, true)); });
    var finished = p.all.length && !p.todo.length;
    if (finished && p.done.length && st.last !== TODAY) {
      st.streak = st.last && days(st.last) === 1 ? (st.streak || 0) + 1 : 1;
      st.last = TODAY; save(RK, st); track('review_day_done', { streak: st.streak });
    }
    document.querySelector('[data-done]').classList.toggle('show', !!(finished && p.done.length));
    if (finished && !p.done.length) {
      var li = document.createElement('li'); li.className = 'rv-item';
      li.textContent = 'مفيش حاجة مستحقة النهارده، محفوظك كله متراجع في ميعاده. تقدر تزوّد محفوظ جديد من متابعة الحفظ.';
      list.appendChild(li);
    }
    var streak = st.last && days(st.last) <= 1 ? (st.streak || 0) : 0;
    var q = function (k) { return document.querySelector('[data-s="' + k + '"]'); };
    q('units').textContent = p.all.length;
    q('due').textContent = p.dueCount;
    q('strong').textContent = p.all.filter(function (u) { return st.u[u.id] && st.u[u.id].b >= 3; }).length;
    q('streak').textContent = streak;
  }

  budgetSel.addEventListener('change', function () { st.budget = +budgetSel.value; save(RK, st); render(); });
  document.querySelector('[data-more]').addEventListener('click', function () {
    st.extra = (st.extra || 0) + 3; st.extraDay = TODAY; save(RK, st); render();
  });
  document.querySelectorAll('[data-quick]').forEach(function (b) {
    b.addEventListener('click', function () {
      var r = b.dataset.quick.split('-'), y = new Date(); y.setDate(y.getDate() - 1);
      for (var n = +r[0]; n <= +r[1]; n++) if (!tracker[n]) tracker[n] = { r: iso(y) };
      save(TK, tracker); track('review_quick_add', { range: b.dataset.quick }); render();
    });
  });
  render();
})();
