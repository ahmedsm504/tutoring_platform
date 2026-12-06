/* مولّد جدول الحلقة (/quran/halaqa-schedule/): بيقسّم المقرر لحصص (حفظ جديد + مراجعة) على أيام الحلقة بالتاريخ.
   كله في المتصفح، وعدد آيات كل سورة جاي من الصفحة. */
(function () {
  'use strict';
  var S = JSON.parse(document.getElementById('hs-surahs').textContent);
  var form = document.getElementById('hs-form'), out = document.getElementById('hs-out'), msg = document.getElementById('hs-msg');
  var DAYS = ['الأحد', 'الاثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت'];
  var lastText = '';
  function $(id) { return document.getElementById(id); }
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function name(n) { return S[n - 1].name; }
  function order() {
    var v = $('hs-plan').value, a, b;
    if (v === 'custom') { a = +$('hs-from').value; b = +$('hs-to').value; } else { a = +v.split('-')[0]; b = +v.split('-')[1]; }
    var o = [], step = a <= b ? 1 : -1;
    for (var n = a; ; n += step) { o.push(n); if (n === b) break; }
    return o;
  }
  // المقاطع: [{parts:[{n, from, to}], label}]
  function chunks(list, k) {
    var out = [], cur = null;
    list.forEach(function (n) {
      var c = S[n - 1].count;
      if (c <= k) {
        if (cur && cur.total + c <= k) { cur.parts.push({ n: n, from: 1, to: c }); cur.total += c; return; }
        cur = { parts: [{ n: n, from: 1, to: c }], total: c }; out.push(cur); return;
      }
      cur = null;
      var a = 1;
      while (a <= c) {
        var b = Math.min(c, a + k - 1);
        if (c - b > 0 && c - b <= Math.max(1, Math.floor(k / 3))) b = c;  // باقي صغير جدًا: يتضم للمقطع
        out.push({ parts: [{ n: n, from: a, to: b }], total: b - a + 1 });
        a = b + 1;
      }
    });
    return out;
  }
  function label(ch) {
    return ch.parts.map(function (p) {
      return 'سورة ' + name(p.n) + (p.from === 1 && p.to === S[p.n - 1].count ? ' كاملة' : ': ' + p.from + '–' + p.to);
    }).join(' + ');
  }
  function fmtY(d) { try { return new Intl.DateTimeFormat('ar-EG', { day: 'numeric', month: 'long', year: 'numeric' }).format(d); } catch (e) { return d.toISOString().slice(0, 10); } }
  function fmt(d) { try { return new Intl.DateTimeFormat('ar-EG', { day: 'numeric', month: 'long' }).format(d); } catch (e) { return d.toISOString().slice(0, 10); } }
  function render() {
    $('hs-custom').hidden = $('hs-plan').value !== 'custom';
    var k = +(form.querySelector('input[name=k]:checked') || {}).value || 5;
    var days = [].slice.call(form.querySelectorAll('input[name=d]:checked')).map(function (x) { return +x.value; });
    var rev = +$('hs-rev').value;
    var names = ($('hs-names').value || '').split('\n').map(function (x) { return x.trim().slice(0, 20); }).filter(Boolean).slice(0, 8);
    out.innerHTML = ''; msg.textContent = '';
    if (!days.length) { msg.textContent = 'اختر يومًا واحدًا على الأقل.'; return; }
    var list = order(), parts = chunks(list, k);
    if (parts.length > 300) { msg.textContent = 'المقرر كبير جدًا لهذا المقدار. اختر مقدارًا أكبر أو سورًا أقل.'; return; }
    var d = $('hs-start').value ? new Date($('hs-start').value + 'T12:00:00') : new Date();
    var rows = [], i = 0, num = 0, since = 0, doneFrom = null, guard = 0;
    while (i < parts.length && guard++ < 2000) {
      if (days.indexOf(d.getDay()) > -1) {
        num++;
        if (rev && since === rev && i > 0) {
          rows.push({ num: num, date: new Date(d), review: true, text: 'مراجعة شاملة: من سورة ' + name(list[0]) + ' إلى ' + label({ parts: [parts[i - 1].parts.slice(-1)[0]] }).replace(/: .*| كاملة/, '') });
          since = 0;
        } else {
          rows.push({ num: num, date: new Date(d), text: label(parts[i]), prev: i > 0 ? label(parts[i - 1]) : '—' });
          i++; since++;
        }
      }
      d.setDate(d.getDate() + 1);
    }
    var title = $('hs-title').value.trim() || 'جدول الحلقة';
    var sheet = el('div', 'sheet'), head = el('div', 'sheet-head'), h = el('div');
    h.appendChild(el('h2', null, title));
    h.appendChild(el('p', null, 'من سورة ' + name(list[0]) + ' إلى سورة ' + name(list[list.length - 1]) + ' · ' + k + ' آيات في الحصة'));
    head.appendChild(h); head.appendChild(el('p', null, 'المعلم/ة: ............'));
    sheet.appendChild(head);
    var sum = el('div', 'hs-sum');
    sum.appendChild(el('span', null, '📚 ' + rows.length + ' حصة'));
    sum.appendChild(el('span', null, '📅 من ' + fmtY(rows[0].date) + ' إلى ' + fmtY(rows[rows.length - 1].date)));
    sum.appendChild(el('span', null, '🗓️ ' + days.map(function (x) { return DAYS[x]; }).join('، ')));
    sheet.appendChild(sum);
    var t = el('table'), thead = el('thead'), tr = el('tr');
    ['#', 'اليوم', 'الحفظ الجديد', 'مراجعة'].concat(names.length ? names : ['ملاحظات']).forEach(function (x) { tr.appendChild(el('th', null, x)); });
    thead.appendChild(tr); t.appendChild(thead);
    var tb = el('tbody'), txt = [title, ''];
    rows.forEach(function (r) {
      var row = el('tr', r.review ? 'review' : '');
      row.appendChild(el('td', null, r.num));
      row.appendChild(el('td', null, DAYS[r.date.getDay()] + ' ' + fmt(r.date)));
      if (r.review) { var c = el('td', 'new', '🔁 ' + r.text); c.colSpan = 2; row.appendChild(c); }
      else { row.appendChild(el('td', 'new', r.text)); row.appendChild(el('td', 'rev', r.prev)); }
      (names.length ? names : ['']).forEach(function () { row.appendChild(el('td')); });
      tb.appendChild(row);
      txt.push(r.num + ') ' + DAYS[r.date.getDay()] + ' ' + fmt(r.date) + ': ' + (r.review ? '🔁 ' + r.text : 'حفظ ' + r.text + (r.prev !== '—' ? ' | مراجعة ' + r.prev : '')));
    });
    t.appendChild(tb); sheet.appendChild(t);
    sheet.appendChild(el('p', 'sheet-foot', 'جدول مجاني من مؤسسة العجمي لتحفيظ القرآن · alagme.com/quran/halaqa-schedule/'));
    out.appendChild(sheet);
    lastText = txt.join('\n');
  }
  try { $('hs-start').value = new Date(Date.now() - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 10); } catch (e) {}
  form.addEventListener('change', render);
  form.addEventListener('input', function (e) { if (e.target.tagName === 'TEXTAREA' || e.target.type === 'text') { clearTimeout(render._t); render._t = setTimeout(render, 300); } });
  $('hs-print').addEventListener('click', function () { if (window.gtag) gtag('event', 'halaqa_print'); window.print(); });
  $('hs-copy').addEventListener('click', function () {
    var ok = function () { msg.textContent = 'تم نسخ الجدول ✔ الصقه في واتساب.'; };
    if (navigator.clipboard) navigator.clipboard.writeText(lastText).then(ok, function () { msg.textContent = 'لم يتم النسخ، حدد الجدول وانسخه يدويًا.'; });
    if (window.gtag) gtag('event', 'halaqa_copy');
  });
  render();
})();
