"""Check that the catalog, capture form and panel coexist in one synthetic pilot."""
import sys

from playwright.sync_api import expect, sync_playwright


def check(origin):
    with sync_playwright() as playwright, playwright.chromium.launch() as browser:
        page = browser.new_page(viewport={'width': 390, 'height': 900})
        response = page.goto(origin + '/pilot/panel')
        assert response and response.status == 200, 'Integrated panel must return HTTP 200'
        registered = page.get_by_role('progressbar', name='Registro de actas')
        corroborated = page.get_by_role('progressbar', name='Corroboración de actas')
        page.get_by_label('Cantón', exact=True).select_option('300')
        page.get_by_label('Dignidad', exact=True).select_option('mayor')
        for bar in (registered, corroborated):
            expect(bar).to_have_attribute('max', '1')
            expect(bar).to_have_attribute('value', '0')
        capture = browser.new_page(viewport={'width': 390, 'height': 900})
        for act, kind, registered_count, corroborated_count in (
            ('DEMO-MVP-M02', 'mesa', '1', '0'), ('DEMO-MVP-J02', 'junta', '1', '1'),
        ):
            capture.goto(origin + '/pilot/registro')
            capture.get_by_label('Número de acta').fill(act)
            capture.get_by_label('Tipo de acta').select_option(kind)
            capture.get_by_role('textbox', name='Mesa', exact=True).fill('DEMO-02')
            capture.get_by_role('button', name='Consultar registro').click()
            expect(capture.get_by_label('Lista A')).to_be_visible()
            for label, value in (('Lista A', '86'), ('Lista B', '42'), ('Blancos', '0'), ('Nulos', '2')):
                capture.get_by_label(label).fill(value)
            capture.get_by_role('button', name='Revisar datos').click()
            with capture.expect_response(lambda r: r.url.endswith('/pilot/actas-confirmadas') and r.request.method == 'POST') as saved:
                capture.get_by_role('button', name='Corroborar con el acta').click()
            assert saved.value.status == (201 if kind == 'mesa' else 200)
            page.get_by_role('button', name='Actualizar panel').click()
            expect(registered).to_have_attribute('value', registered_count)
            expect(corroborated).to_have_attribute('value', corroborated_count)
        response = capture.goto(origin + '/loja')
        assert response and response.status == 200
        capture.get_by_label('Cantón', exact=True).select_option('325')
        capture.get_by_label('Dignidad', exact=True).select_option('council')
        expect(capture.locator('#list-entries img[alt="Retrato de TOMAS BUSTAMANTE"]')).to_be_visible()
        print('Integrated synthetic capture → corroboration → progress; offline Loja portrait visible')


if __name__ == '__main__':
    check(sys.argv[1])
