/* التذكير اليومي بالإشعارات (reminders app): الزائر بيختار الساعة، والإذن بيتطلب بس لما يدوس.
   التوكن بييجي من سكريبت Firebase في base.html (window.alagmePush). */
(function () {
  'use strict';
  if (window.__reminderBound) return;
  window.__reminderBound = true;
  var EN = document.documentElement.lang === 'en';
  var LABEL = EN ? { 8: '8 am', 13: '1 pm', 17: '5 pm', 20: '8 pm', 22: '10 pm' }
                 : { 8: '8 الصبح', 13: '1 الضهر', 17: '5 العصر', 20: '8 بالليل', 22: '10 بالليل' };
  var T = EN ? {
    on: function (h, weekly) { return '✓ The reminder is on, every ' + (weekly ? 'Friday' : 'day') + ' at ' + h + '.'; },
    unsupported: 'This browser does not support notifications. On iPhone: add the site to your Home Screen from the Share button, then open it from there.',
    denied: 'Notifications are blocked for this site in your browser settings. Allow them from the lock icon next to the address so the reminder can work.',
    asking: 'Allow notifications in the message that appears…',
    need: 'We need permission to send notifications to remind you. If you blocked it, allow it in your browser’s site settings.',
    error: 'Something went wrong. Please try again.', failed: 'Notifications could not be turned on. Please try again.',
    off: 'The reminder is off.'
  } : {
    on: function (h, weekly) { return '✓ التذكير شغال كل ' + (weekly ? 'جمعة' : 'يوم') + ' الساعة ' + h + '.'; },
    unsupported: 'المتصفح ده مش بيدعم الإشعارات. على الآيفون: ضيف الموقع للشاشة الرئيسية من زرار المشاركة، وافتحه من هناك.',
    denied: 'الإشعارات مقفولة للموقع ده من إعدادات المتصفح. افتحها من علامة القفل جنب الرابط عشان التذكير يشتغل.',
    asking: 'وافق على الإشعارات من الرسالة اللي هتظهر…',
    need: 'محتاجين إذن الإشعارات عشان نفكّرك. لو رفضته، افتحه من إعدادات الموقع في المتصفح.',
    error: 'حصل خطأ، جرّب تاني.', failed: 'حصل خطأ في تفعيل الإشعارات، جرّب تاني.',
    off: 'وقفنا التذكير.'
  };
  var COURSE_KEY = EN ? 'tajweed-course-en-v1' : 'tajweed-course-v1';
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} }
  function post(url, body) {
    return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(function (r) { return r.json(); });
  }
  function track(name, params) { if (window.gtag) window.gtag('event', name, params || {}); }
  function courseProgress() {
    try { var d = JSON.parse(localStorage.getItem(COURSE_KEY)) || {}; var n = 0; while (d.done && d.done[n + 1]) n++; return n; } catch (e) { return 0; }
  }
  function token(ask) {
    if (window.__pushToken) return Promise.resolve(window.__pushToken);
    if (window.alagmePush) return window.alagmePush(ask);
    // سكريبت الإشعارات لسه بيتحمّل: نستنى ثانية ونجرب
    return new Promise(function (ok) { setTimeout(function () { ok(window.alagmePush ? window.alagmePush(ask) : null); }, 1200); });
  }

  function bind(box) {
    var kind = box.dataset.reminderBox, key = 'reminder-' + kind + (EN ? '-en' : '');
    var on = box.querySelector('[data-reminder]'), off = box.querySelector('[data-reminder-off]');
    var sel = box.querySelector('[data-reminder-hour]'), msg = box.querySelector('[data-reminder-msg]'), hourLabel = box.querySelector('.rm-hour');
    function show() {
      var h = get(key);
      on.hidden = !!h; hourLabel.hidden = !!h; off.hidden = !h;
      msg.textContent = h ? T.on(LABEL[h] || h + ':00', kind === 'weekly') : '';
    }
    // نفس شرط سكريبت Firebase في base.html (اللي بيعرّف window.alagmePush بعد السكريبت ده)
    if (!('Notification' in window) || !('serviceWorker' in navigator)) {
      on.disabled = true;
      msg.textContent = T.unsupported;
      return;
    }
    if (Notification.permission === 'denied') {
      msg.textContent = T.denied;
    }
    show();
    on.addEventListener('click', function () {
      on.disabled = true;
      msg.textContent = T.asking;
      token(true).then(function (t) {
        if (!t) { msg.textContent = T.need; on.disabled = false; return; }
        var hour = +(sel ? sel.value : 20);
        return post('/reminders/subscribe/', { token: t, kind: kind, hour: hour, tz: new Date().getTimezoneOffset(), lang: EN ? 'en' : 'ar',
                                               progress: kind === 'course' ? courseProgress() : 0 }).then(function (res) {
          on.disabled = false;
          if (res && res.ok) { set(key, String(hour)); show(); track('reminder_on', { kind: kind, hour: hour }); }
          else msg.textContent = T.error;
        });
      }).catch(function () { on.disabled = false; msg.textContent = T.failed; });
    });
    off.addEventListener('click', function () {
      token(false).then(function (t) {
        if (t) post('/reminders/unsubscribe/', { token: t, kind: kind });
        set(key, null); show(); msg.textContent = T.off;
        track('reminder_off', { kind: kind });
      });
    });
  }

  function syncCourse() {
    if (!get(EN ? 'reminder-course-en' : 'reminder-course') || !window.__pushToken) return;
    post('/reminders/progress/', { token: window.__pushToken, kind: 'course', progress: courseProgress() });
  }
  window.addEventListener('alagme:course-progress', syncCourse);
  window.addEventListener('alagme:push-token', syncCourse);

  function init() { document.querySelectorAll('[data-reminder-box]').forEach(bind); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
