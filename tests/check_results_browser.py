"""Verify the synthetic results page styling on both supported URLs."""
import sys

from playwright.sync_api import expect, sync_playwright


def check(origin):
    with sync_playwright() as playwright, playwright.chromium.launch() as browser:
        failures = []
        for width in (390, 1440):
            page = browser.new_page(viewport={'width': width, 'height': 900})
            for path in ('/results', '/resultados'):
                response = page.goto(origin + path)
                if response.status != 200:
                    failures.append(f'{path} at {width}px: HTTP {response.status}')
                    continue
                expect(page.get_by_role('heading', name='Resultados · dignidad sintética única')).to_be_visible()
                expect(page.get_by_text('Datos sintéticos · Resultados no oficiales')).to_be_visible()
                expect(page.locator('dl dt')).to_have_count(6)
                expect(page.get_by_role('link', name='Descargar CSV')).to_have_attribute('href', '/results.csv')
                expect(page.get_by_role('link', name='Actas')).to_have_attribute('href', '/')
                if page.locator('dl').evaluate("el => getComputedStyle(el).display") != 'grid':
                    failures.append(f'{path} at {width}px: results CSS did not apply')
                assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
            page.close()
        assert not failures, '\n'.join(failures)
        print('390px and 1440px: results routes and computed CSS passed')


if __name__ == '__main__':
    check(sys.argv[1])
