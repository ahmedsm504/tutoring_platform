// الصفحات العامة ممكن تيجي من كاش Cloudflare من غير توكن CSRF: نجيب التوكن أول ما الزائر يبدأ يكتب في فورم
// ([data-csrf-lazy]) أو قبل الإرسال لو لسه مجاش. window.alagmeCsrf() بترجع Promise بالتوكن (للتصويت وغيره).
(function () {
  var pending = null;
  function fill(t) { document.querySelectorAll('input[name=csrfmiddlewaretoken]').forEach(function (i) { i.value = t; }); }
  function get() {
    if (!pending) {
      pending = fetch('/csrf/', { credentials: 'same-origin', cache: 'no-store' })
        .then(function (r) { return r.json(); })
        .then(function (d) { fill(d.token); return d.token; })
        .catch(function (e) { pending = null; throw e; });
    }
    return pending;
  }
  window.alagmeCsrf = get;
  document.querySelectorAll('form[data-csrf-lazy]').forEach(function (f) {
    f.addEventListener('focusin', function () { get().catch(function () {}); }, { once: true });
    f.addEventListener('submit', function (e) {
      var i = f.querySelector('input[name=csrfmiddlewaretoken]');
      if (i && !i.value) {
        e.preventDefault();
        get().then(function () { HTMLFormElement.prototype.submit.call(f); }).catch(function () { alert('حصلت مشكلة في الاتصال، جرّب تاني'); });
      }
    });
  });
})();
