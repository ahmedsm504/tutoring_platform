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
    askEveryone();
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

// كل زائر بنسأله مرة: «تحب يوصلك إشعار بكل جديد؟» (كارت صغير تحت، بعد 12 ثانية أو لما ينزل في الصفحة).
// الإذن الحقيقي من المتصفح بيتطلب بس لو داس «فعّل». «لا شكرًا» = مانسألش تاني أسبوعين، و× = 3 أيام.
function askEveryone() {
  const KEY = 'push-ask-until';
  try { if (Number(localStorage.getItem(KEY) || 0) > Date.now()) return; } catch (e) { return; }
  const en = (document.documentElement.lang || '').startsWith('en');
  const T = en
    ? { q: 'Get notified about every new article and answer?', s: 'A light browser notification. Turn it off anytime.', y: 'Turn on', n: 'No thanks' }
    : { q: 'تحب يوصلك إشعار بكل مقال وسؤال جديد؟', s: 'إشعار خفيف على الموبايل أو الكمبيوتر، وتقدر تلغيه في أي وقت.', y: 'فعّل الإشعارات', n: 'لا شكرًا' };
  let shown = false;
  const later = (days) => { try { localStorage.setItem(KEY, String(Date.now() + days * 864e5)); } catch (e) {} };
  function show() {
    if (shown || Notification.permission !== 'default') return;
    shown = true;
    window.removeEventListener('scroll', onScroll);
    const box = document.createElement('div');
    box.className = 'push-ask';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-label', T.q);
    box.dir = en ? 'ltr' : 'rtl';
    box.innerHTML = '<span class="push-ask-ico" aria-hidden="true">🔔</span><p><strong></strong><span></span></p>'
      + '<div class="push-ask-btns"><button type="button" class="push-ask-yes"></button><button type="button" class="push-ask-no"></button></div>'
      + '<button type="button" class="push-ask-x" aria-label="×">×</button>';
    box.querySelector('strong').textContent = T.q;
    box.querySelector('p span').textContent = T.s;
    box.querySelector('.push-ask-yes').textContent = T.y;
    box.querySelector('.push-ask-no').textContent = T.n;
    const close = () => { box.classList.remove('on'); setTimeout(() => box.remove(), 250); };
    box.querySelector('.push-ask-yes').addEventListener('click', () => {
      later(30); close();
      window.alagmePush(true).catch(reportPushError);
    });
    box.querySelector('.push-ask-no').addEventListener('click', () => { later(14); close(); });
    box.querySelector('.push-ask-x').addEventListener('click', () => { later(3); close(); });
    document.body.appendChild(box);
    requestAnimationFrame(() => box.classList.add('on'));
  }
  // طول الصفحة بيتقاس مرة وبعدين لما الشاشة تتغير بس، مش مع كل سكرول (قراءته كل مرة بتبطّأ التفاعل على الموبايل)
  let maxH = 0;
  const measure = () => { maxH = document.documentElement.scrollHeight - innerHeight; };
  window.addEventListener('resize', measure, { passive: true });
  function onScroll() {
    if (!maxH) measure();
    if (maxH > 0 && scrollY / maxH > 0.35) {
      window.removeEventListener('scroll', onScroll);
      show();
    }
  }
  setTimeout(() => {
    window.addEventListener('scroll', onScroll, { passive: true });
    setTimeout(show, 8000);
  }, 4000);
}
