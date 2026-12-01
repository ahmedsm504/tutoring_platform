/* التذكير اليومي بالإشعارات (reminders app): الزائر بيختار الساعة، والإذن بيتطلب بس لما يدوس.
   التوكن بييجي من سكريبت Firebase في base.html (window.alagmePush). */
(function () {
  'use strict';
  if (window.__reminderBound) return;
  window.__reminderBound = true;
  var LABEL = { 8: '8 الصبح', 13: '1 الضهر', 17: '5 العصر', 20: '8 بالليل', 22: '10 بالليل' };
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} }
  function post(url, body) {
    return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(function (r) { return r.json(); });
  }
  function track(name, params) { if (window.gtag) window.gtag('event', name, params || {}); }
  function courseProgress() {
    try { var d = JSON.parse(localStorage.getItem('tajweed-course-v1')) || {}; var n = 0; while (d.done && d.done[n + 1]) n++; return n; } catch (e) { return 0; }
  }
  function token(ask) {
    if (window.__pushToken) return Promise.resolve(window.__pushToken);
    if (window.alagmePush) return window.alagmePush(ask);
    // سكريبت الإشعارات لسه بيتحمّل: نستنى ثانية ونجرب
    return new Promise(function (ok) { setTimeout(function () { ok(window.alagmePush ? window.alagmePush(ask) : null); }, 1200); });
  }

  function bind(box) {
    var kind = box.dataset.reminderBox, key = 'reminder-' + kind;
    var on = box.querySelector('[data-reminder]'), off = box.querySelector('[data-reminder-off]');
    var sel = box.querySelector('[data-reminder-hour]'), msg = box.querySelector('[data-reminder-msg]'), hourLabel = box.querySelector('.rm-hour');
    function show() {
      var h = get(key);
      on.hidden = !!h; hourLabel.hidden = !!h; off.hidden = !h;
      msg.textContent = h ? '✓ التذكير شغال كل يوم الساعة ' + (LABEL[h] || h + ':00') + '.' : '';
    }
    // نفس شرط سكريبت Firebase في base.html (اللي بيعرّف window.alagmePush بعد السكريبت ده)
    if (!('Notification' in window) || !('serviceWorker' in navigator)) {
      on.disabled = true;
      msg.textContent = 'المتصفح ده مش بيدعم الإشعارات. على الآيفون: ضيف الموقع للشاشة الرئيسية من زرار المشاركة، وافتحه من هناك.';
      return;
    }
    if (Notification.permission === 'denied') {
      msg.textContent = 'الإشعارات مقفولة للموقع ده من إعدادات المتصفح. افتحها من علامة القفل جنب الرابط عشان التذكير يشتغل.';
    }
    show();
    on.addEventListener('click', function () {
      on.disabled = true;
      msg.textContent = 'وافق على الإشعارات من الرسالة اللي هتظهر…';
      token(true).then(function (t) {
        if (!t) { msg.textContent = 'محتاجين إذن الإشعارات عشان نفكّرك. لو رفضته، افتحه من إعدادات الموقع في المتصفح.'; on.disabled = false; return; }
        var hour = +(sel ? sel.value : 20);
        return post('/reminders/subscribe/', { token: t, kind: kind, hour: hour, tz: new Date().getTimezoneOffset(),
                                               progress: kind === 'course' ? courseProgress() : 0 }).then(function (res) {
          on.disabled = false;
          if (res && res.ok) { set(key, String(hour)); show(); track('reminder_on', { kind: kind, hour: hour }); }
          else msg.textContent = 'حصل خطأ، جرّب تاني.';
        });
      }).catch(function () { on.disabled = false; msg.textContent = 'حصل خطأ في تفعيل الإشعارات، جرّب تاني.'; });
    });
    off.addEventListener('click', function () {
      token(false).then(function (t) {
        if (t) post('/reminders/unsubscribe/', { token: t, kind: kind });
        set(key, null); show(); msg.textContent = 'وقفنا التذكير.';
        track('reminder_off', { kind: kind });
      });
    });
  }

  function syncCourse() {
    if (!get('reminder-course') || !window.__pushToken) return;
    post('/reminders/progress/', { token: window.__pushToken, kind: 'course', progress: courseProgress() });
  }
  window.addEventListener('alagme:course-progress', syncCourse);
  window.addEventListener('alagme:push-token', syncCourse);

  function init() { document.querySelectorAll('[data-reminder-box]').forEach(bind); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
