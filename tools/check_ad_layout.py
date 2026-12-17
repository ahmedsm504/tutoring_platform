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
    assert not page.locator('form .ad-slot, .table-wrap .ad-slot, blockquote .ad-slot, .inline-cta .ad-slot, .pcard .ad-slot, .answer .ad-slot').count()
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
    assert page.locator('.ad-slot > .ad-caption:visible').count() == page.locator('.ad-slot').count(), path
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


def check_mobile_width(page, path):
    """Exercise late, oversized banners in a real mobile viewport, including rotation."""
    assert page.goto(BASE + path).ok
    page.evaluate('document.fonts.ready')
    page.evaluate("""() => {
        const column = document.querySelector('.pcard, .answer-body, .with-aside > div') ||
                       document.querySelector('main .container');
        const auto = document.createElement('div');
        auto.className = 'google-auto-placed';
        auto.innerHTML = '<ins class="adsbygoogle" style="display:block;width:100vw"></ins>';
        column.append(auto);
        for (const ad of document.querySelectorAll('ins[data-ad-slot], .google-auto-placed > ins')) {
            ad.dataset.adStatus = 'filled';
            if (ad.dataset.adSlot) ad.style.width = '728px';
            ad.innerHTML = '<div style="width:728px"><iframe title="mock banner" width="728" height="90"></iframe></div>';
        }
        const table = document.createElement('div');
        table.className = 'table-wrap';
        table.id = 'mock-table';
        table.innerHTML = '<table style="min-width:960px"><tr><td>Wide table</td></tr></table>';
        column.append(table);
    }""")
    for width, height in [(360, 800), (800, 360), (320, 568), (390, 844)]:
        page.set_viewport_size({'width': width, 'height': height})
        # innerWidth itself can expand to the width of an overflowing ad on mobile.
        assert page.evaluate("""w => {
            const root = document.documentElement;
            if (root.clientWidth !== w || root.scrollWidth !== w || innerWidth !== w) return false;
            for (const left of [-200, 200]) {
                window.scrollTo({left, behavior:'instant'});
                if (scrollX !== 0) return false;
            }
            const table = document.querySelector('#mock-table');
            table.scrollLeft = getComputedStyle(table).direction === 'rtl' ? -50 : 50;
            return Math.abs(table.scrollLeft) > 0;
        }""", width), (path, width)
        # A clipped frame could pass a document-width check while losing part of the ad.
        assert page.locator('iframe[title="mock banner"]').evaluate_all("""frames =>
            frames.length >= 2 && frames.every(frame => {
                const r = frame.getBoundingClientRect();
                return r.width > 0 && r.left >= 0 && r.right <= document.documentElement.clientWidth;
            })"""), (path, width)


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=which('chromium'))
        page = browser.new_page(reduced_motion='reduce', service_workers='block')
        page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE + '/') else r.abort())
        for path in ('/', '/en/', '/fr/', '/blog/', '/blog/noon-sakinah-tanween-rules/',
                     '/questions/', '/questions/topic/hifz/', '/questions/question/how-long-does-it-take-to-learn-tajweed/'):
            check(page, path)
            print('Passed', path)
        mobile = browser.new_page(is_mobile=True, has_touch=True, reduced_motion='reduce', service_workers='block',
                                  viewport={'width': 360, 'height': 800})
        mobile.route('**/*', lambda r: r.continue_() if r.request.url.startswith(BASE + '/') else r.abort())
        for path in ('/blog/noon-sakinah-tanween-rules/', '/en/blog/', '/questions/',
                     '/questions/question/how-long-does-it-take-to-learn-tajweed/'):
            check_mobile_width(mobile, path)
            print('Passed mobile banners', path)
        for path in ('/blog/noon-sakinah-tanween-rules/amp/',
                     '/questions/question/how-long-does-it-take-to-learn-tajweed/amp/'):
            assert mobile.goto(BASE + path).ok
            # AMP's external runtime is blocked. Model its full-width ad inside the page.
            mobile.add_style_tag(content='amp-ad { display:block; width:100vw; height:320px }')
            assert mobile.locator('amp-ad').evaluate("""ad => {
                const rect = ad.getBoundingClientRect();
                const root = document.documentElement;
                return root.scrollWidth === root.clientWidth && rect.left === 0 && rect.width === root.clientWidth;
            }"""), path
            print('Passed AMP banner', path)
        browser.close()
