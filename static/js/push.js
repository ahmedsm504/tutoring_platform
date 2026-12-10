// إشعارات Firebase (Web Push) للموقع كله وبوابة الطالب.
// - مبتطلبش الإذن أول ما الصفحة تفتح (جوجل بيعتبرها تجربة سيئة): لو الزائر وافق قبل كده بنجدد التوكن بهدوء،
//   وإلا بيظهر زرار/كارت يفعّلها بنفسه ([data-push-card] / [data-push-enable] / #enable-push).
// - /save-fcm-token/ من غير CSRF token في الصفحة (عشان الصفحات العامة تتخزن في كاش Cloudflare)؛
//   السيرفر بيربط التوكن بالحساب بس لو الطلب جاي من نفس الموقع.
const SELF = document.getElementById('push-js');
const ICON = (SELF && SELF.dataset.icon) || '/favicon.ico';
const save = (body) => fetch('/save-fcm-token/', {
  method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
});
// أي خطأ في الاشتراك بيتسجل عندنا (بيظهر في /admin/push-status/) بدل ما يضيع
const reportPushError = (e) => {
  try {
    console.error('push init failed', e);
    save({ client_error: String((e && (e.code || e.name)) || '') + ': ' + String((e && e.message) || e).slice(0, 300), page: location.pathname });
  } catch (x) {}
};

if ('Notification' in window && 'serviceWorker' in navigator) {
  async function initPush(ask) {
    const [{ initializeApp }, { getMessaging, getToken, onMessage }] = await Promise.all([
      import('https://www.gstatic.com/firebasejs/10.7.0/firebase-app.js'),
      import('https://www.gstatic.com/firebasejs/10.7.0/firebase-messaging.js'),
    ]);
    if (ask && Notification.permission !== 'granted') {
      if (await Notification.requestPermission() !== 'granted') return;
    }
    const app = initializeApp({
      apiKey: 'AIzaSyC-X81jKdtfaMRblBEsIEl01OVga2Hqe2E',
      authDomain: 'alagme-notifications.firebaseapp.com',
      projectId: 'alagme-notifications',
      storageBucket: 'alagme-notifications.firebasestorage.app',
      messagingSenderId: '914317417493',
      appId: '1:914317417493:web:2a9acda899a263a1c1821c',
    });
    const messaging = getMessaging(app);
    const registration = await navigator.serviceWorker.register('/firebase-messaging-sw.js');
    const token = await getToken(messaging, {
      vapidKey: 'BDJXpC_xK5MZzmk7-qA1wiNAOYsOSIHZ6dWbjMGmX8p0hE9IB_Tp_lutxtN8tUC_hfqvlRym_3AniPt8IvfwmBQ',
      serviceWorkerRegistration: registration,
    });
    if (token) {
      window.__pushToken = token;
      save({ token });
      window.dispatchEvent(new CustomEvent('alagme:push-token', { detail: token }));
    }
    // الإشعار وهو فاتح الموقع: نعرضه من الـ service worker عشان الضغط عليه يفتح الصفحة
    onMessage(messaging, (payload) => {
      const n = payload.notification || {};
      const d = payload.data || {};
      const url = d.url || (payload.fcmOptions && payload.fcmOptions.link) || '/';
      const title = n.title || d.title;
      if (title) registration.showNotification(title, { body: n.body || d.body || '', icon: ICON, dir: 'auto', tag: d.tag, data: { url } });
    });
    document.querySelectorAll('#enable-push, [data-push-card]').forEach((el) => { el.hidden = true; });
    document.querySelectorAll('[data-push-on]').forEach((el) => { el.hidden = false; });
    return token;
  }
  // التذكير اليومي (static/js/reminders.js) بيطلب التوكن من هنا: بيسأل عن الإذن لما الزائر يدوس
  window.alagmePush = (ask) => initPush(ask);
  if (Notification.permission === 'granted') {
    const idle = window.requestIdleCallback || ((f) => setTimeout(f, 3000));
    idle(() => initPush(false).catch(reportPushError));
    document.querySelectorAll('[data-push-on]').forEach((el) => { el.hidden = false; });
  } else if (Notification.permission === 'default') {
    let dismissed = false;
    try { dismissed = localStorage.getItem('push-card-dismissed') === '1'; } catch (e) {}
    const btn = document.getElementById('enable-push');
    if (btn) btn.hidden = false;
    document.querySelectorAll('[data-push-card]').forEach((card) => {
      if (!dismissed || card.hasAttribute('data-push-always')) card.hidden = false;
    });
    document.querySelectorAll('#enable-push, [data-push-enable]').forEach((el) => {
      el.addEventListener('click', () => initPush(true).catch(reportPushError));
    });
    document.querySelectorAll('[data-push-dismiss]').forEach((el) => {
      el.addEventListener('click', () => {
        document.querySelectorAll('[data-push-card]').forEach((c) => { c.hidden = true; });
        try { localStorage.setItem('push-card-dismissed', '1'); } catch (e) {}
      });
    });
  } else {
    document.querySelectorAll('[data-push-blocked]').forEach((el) => { el.hidden = false; });
  }
}
