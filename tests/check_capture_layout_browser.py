"""Verify the synthetic PNG upload screen in Chrome."""
import sys

from playwright.sync_api import expect, sync_playwright


def check(origin):
    with sync_playwright() as playwright, playwright.chromium.launch() as browser:
        for width in (390, 1440):
            page = browser.new_page(viewport={'width': width, 'height': 900})
            response = page.goto(origin + '/')
            assert response and response.status == 200
            expect(page.get_by_role('heading', name='Captura de demostración')).to_be_visible()
            expect(page.get_by_text('Datos sintéticos · Resultados no oficiales')).to_be_visible()
            form = page.locator('form[action="/captures"]')
            expect(form).to_have_attribute('enctype', 'multipart/form-data')
            expect(form).to_have_attribute('method', 'post')
            expect(form.get_by_label('Junta')).to_be_visible()
            expect(form.get_by_label('Imagen PNG')).to_have_attribute('accept', 'image/png')
            expect(form.get_by_role('button', name='Guardar acta')).to_be_visible()
            assert form.evaluate("element => getComputedStyle(element).display") == 'grid', 'Upload CSS did not apply'
            assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
            page.close()
        print('390px and 1440px: upload CSS and synthetic form contract passed')


if __name__ == '__main__':
    check(sys.argv[1])
