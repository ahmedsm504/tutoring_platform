"""Browser smoke test against a local Django server. No third-party requests.

Optional test dependency: pip install playwright && playwright install chromium
Start manage.py runserver, then run python tools/check_ad_layout.py.
"""
import os
from shutil import which

from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:' + os.getenv('DJANGO_PORT', '8000')
SIZES = [(320, 568), (412, 915), (768, 1024), (844, 390), (1181, 700), (1481, 900), (1920, 1080)]


def check(page, path):
    response = page.goto(BASE + path)
    assert response.ok, (path, response.status)
    page.evaluate('document.fonts.ready')
    assert page.locator('.ad-multiplex').count() == 1, path
    assert not page.locator('form .ad-slot, .table-wrap .ad-slot, blockquote .ad-slot, .inline-cta .ad-slot').count()
    page.evaluate("""() => {
        for (const ad of document.querySelectorAll('ins[data-ad-slot]')) {
            ad.dataset.adsbygoogleStatus = 'done';
            ad.dataset.adStatus = 'filled';
            ad.style.height = '250px';
        }
        const anchor = document.createElement('ins');
        anchor.className = 'adsbygoogle';
        anchor.id = 'mock-anchor';
        anchor.style.cssText = 'position:fixed;bottom:0;left:0;width:100%;height:80px';
        document.body.append(anchor);
    }""")
    for width, height in SIZES:
        page.set_viewport_size({'width': width, 'height': height})
        page.wait_for_function("document.querySelector('.fab-wa').getBoundingClientRect().bottom <= innerHeight - 80")
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (path, width)
        assert page.locator('.ad-in-article > ins').evaluate_all("""ads => ads.every(ad => {
            const rect = ad.getBoundingClientRect();
            return rect.width >= 250 && rect.left >= 0 && rect.right <= innerWidth;
        })"""), (path, width)
        if width <= 1180:
            menu = page.locator('.menu-btn')
            assert menu.bounding_box()['width'] >= 42, (path, width)
            menu.click()
            page.locator('#mock-anchor').evaluate("ad => ad.style.height = '100px'")
            page.wait_for_function("document.querySelector('#site-nav').getBoundingClientRect().bottom <= innerHeight - 100")
            assert page.locator('#site-nav').evaluate('nav => nav.scrollWidth <= nav.clientWidth')
            page.keyboard.press('Escape')
            page.locator('#mock-anchor').evaluate("ad => ad.style.height = '80px'")
    page.locator('#mock-anchor').evaluate("ad => { ad.style.bottom = ''; ad.style.top = '0'; }")
    page.wait_for_function("document.querySelector('.site-header').getBoundingClientRect().top >= 80")
    assert page.evaluate("""document.querySelector('main').getBoundingClientRect().top >=
                            document.querySelector('.site-header').getBoundingClientRect().bottom""")
    page.locator('#mock-anchor').evaluate("ad => ad.remove()")
    page.wait_for_function("document.querySelector('.site-header').getBoundingClientRect().top === 0")
    page.evaluate("document.querySelectorAll('ins[data-ad-slot]').forEach(ad => ad.dataset.adStatus = 'unfilled')")
    assert not page.locator('.ad-slot:visible, .ad-feed:visible').count()


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=which('chromium'))
        page = browser.new_page(reduced_motion='reduce', service_workers='block')
        page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE + '/') else r.abort())
        for path in ('/', '/en/', '/fr/', '/blog/', '/blog/noon-sakinah-tanween-rules/',
                     '/questions/', '/questions/topic/hifz/', '/questions/question/how-long-does-it-take-to-learn-tajweed/'):
            check(page, path)
            print('Passed', path)
        browser.close()
