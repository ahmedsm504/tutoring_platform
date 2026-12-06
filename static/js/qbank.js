/* بنك الأسئلة الدينية للأطفال (/kids/questions/<topic>/): الأسئلة وإجاباتها في الصفحة نفسها (للبحث ولولي الأمر)،
   والسكريبت ده بيخليها مسابقة: الطفل يضغط على اختيار، يظهر الصح والدليل، وكل 3 أسئلة (جولة) نجومها بتتسجل
   في مخزن نجوم ركن الأطفال (window.kdAward من static/js/kids.js). */
(function () {
  'use strict';
  var list = document.querySelector('.qb-list');
  if (!list) return;
  var EN = document.documentElement.lang === 'en';
  var qs = [].slice.call(list.querySelectorAll('.qb-q'));
  var rounds = {};
  qs.forEach(function (li) {
    var r = li.dataset.round;
    (rounds[r] = rounds[r] || { items: [], answered: 0, right: 0 }).items.push(li);
  });
  function award(id, n) { if (window.kdAward) window.kdAward(id, n); }
  function done() {
    var all = qs.filter(function (li) { return !li.hidden; });
    var answered = all.filter(function (li) { return li.classList.contains('qb-answered'); });
    if (!all.length || answered.length !== all.length) return;
    var right = answered.filter(function (li) { return li.classList.contains('qb-right'); }).length;
    var box = document.getElementById('qb-done');
    box.textContent = EN ? (right === all.length ? 'MashaAllah! You got every question right 🎉' :
      'Well done! You got ' + right + ' of ' + all.length + ' right. Read the proofs and try again tomorrow 🌟') :
      (right === all.length ? 'ما شاء الله! أجبت كل الأسئلة إجابة صحيحة 🎉' :
      'أحسنت! أجبت ' + right + ' من ' + all.length + ' إجابة صحيحة. اقرأ الأدلة وحاول مرة أخرى غدًا 🌟');
    box.hidden = false;
    // تحدّى أصحابك: رسالة واتساب جاهزة بنتيجتك ورابط نفس الأسئلة
    var msg = EN ? 'I got ' + right + ' of ' + all.length + ' in this Islamic quiz for kids. Can you beat me? ' :
      'جبت ' + right + ' من ' + all.length + ' في مسابقة الأسئلة الدينية دي. تقدر تغلبني؟ ';
    var a = document.createElement('a');
    a.className = 'btn btn-gold'; a.style.marginTop = '10px'; a.style.display = 'inline-flex';
    a.href = 'https://wa.me/?text=' + encodeURIComponent(msg + location.origin + location.pathname);
    a.target = '_blank'; a.rel = 'noopener';
    a.textContent = EN ? '📲 Challenge a friend on WhatsApp' : '📲 تحدّى صاحبك على واتساب';
    a.addEventListener('click', function () { if (window.gtag) window.gtag('event', 'share', { method: 'whatsapp_challenge', item_id: location.pathname }); });
    box.appendChild(document.createElement('br')); box.appendChild(a);
  }
  qs.forEach(function (li) {
    var answer = +li.dataset.answer, btns = li.querySelectorAll('.kd-opt'), det = li.querySelector('details');
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        if (li.classList.contains('qb-answered')) return;
        var ok = +b.dataset.i === answer;
        li.classList.add('qb-answered', ok ? 'qb-right' : 'qb-wrong');
        btns.forEach(function (x) { x.disabled = true; if (+x.dataset.i === answer) x.classList.add('ok'); });
        if (!ok) b.classList.add('bad');
        det.open = true;
        var r = rounds[li.dataset.round];
        r.answered++; if (ok) r.right++;
        if (r.answered === r.items.length) award(li.dataset.round, r.right);
        if (window.gtag) window.gtag('event', 'kids_qbank_answer', { q: li.id, ok: ok });
        done();
      });
    });
  });
  // فلتر السن
  var chips = document.querySelectorAll('[data-age]');
  chips.forEach(function (c) {
    if (c.tagName !== 'BUTTON') return;
    c.addEventListener('click', function () {
      var a = c.dataset.age;
      chips.forEach(function (x) { if (x.tagName === 'BUTTON') x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); });
      qs.forEach(function (li) { li.hidden = !!a && li.dataset.age !== a; });
    });
  });
  // أظهر/أخفِ كل الإجابات (لولي الأمر والمعلم)
  var showAll = document.getElementById('qb-show-all');
  if (showAll) showAll.addEventListener('click', function () {
    var on = showAll.getAttribute('aria-pressed') !== 'true';
    showAll.setAttribute('aria-pressed', on ? 'true' : 'false');
    showAll.textContent = EN ? (on ? '🙈 Hide answers' : '👁️ Show all answers') : (on ? '🙈 أخفِ الإجابات' : '👁️ أظهر كل الإجابات');
    qs.forEach(function (li) { li.querySelector('details').open = on; });
  });
})();
