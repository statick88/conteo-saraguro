"""Exercise panel progress and evidence against disposable PostgreSQL data."""
import sys

from playwright.sync_api import expect, sync_playwright


def check(origin):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for width, mesa, offset in ((390, 'DEMO-03', 0), (1440, 'DEMO-07', 1)):
            page = browser.new_page(viewport={'width': width, 'height': 900})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            response = page.goto(origin + '/pilot/panel')
            assert response.status == 200, f'Expected panel page, got {response.status}'
            expect(page.get_by_role('heading', name='Panel de actas')).to_be_visible()
            registered = page.get_by_role('progressbar', name='Registro de actas')
            corroborated = page.get_by_role('progressbar', name='Corroboración de actas')
            expect(registered).to_have_attribute('max', '3')
            expect(page.get_by_label('Cantón', exact=True).locator('option')).to_have_count(17)
            expect(page.get_by_label('Parroquia', exact=True).locator('option')).to_have_count(105)
            expect(page.get_by_label('Dignidad', exact=True).locator('option')).to_have_count(5)

            def submit(act, value, kind, status):
                response = page.request.post(origin + '/pilot/actas-confirmadas', data={
                    'process': 'DEMO-2027', 'mesa': mesa, 'dignity': 'mayor', 'act': act,
                    'kind': kind, 'confirmed': True,
                    'votes': {'options': {'DEMO-A': value, 'DEMO-B': 42}, 'blanks': 0, 'nulls': 2}})
                assert response.status == status, response.text()
                page.get_by_role('button', name='Actualizar panel').click()

            page.get_by_label('Cantón', exact=True).select_option('305')
            page.get_by_label('Parroquia', exact=True).select_option('305|4145')
            expect(registered).to_have_attribute('max', '2')
            expect(registered).to_have_attribute('value', str(offset))
            submit('DEMO-M-' + str(width), 86, 'mesa', 201)
            expect(registered).to_have_attribute('value', str(offset + 1))
            expect(corroborated).to_have_attribute('value', '0')
            submit('DEMO-J-' + str(width), 86, 'junta', 200)
            expect(corroborated).to_have_attribute('value', '1')
            expect(page.locator('#results')).to_contain_text('86')
            submit('DEMO-X-' + str(width), 95, 'junta', 409)
            expect(corroborated).to_have_attribute('value', '0')
            expect(page.locator('#results')).not_to_contain_text('86')
            page.get_by_role('button', name=f'Ver historial de {mesa}').click()
            dialog = page.get_by_role('dialog')
            for text in ('Captura original', 'Corroborada', 'Diferencia por revisar', '86', '95'):
                expect(dialog).to_contain_text(text)
            page.keyboard.press('Escape')
            expect(dialog).to_be_hidden()
            page.get_by_role('button', name='Ver toda la provincia').click()
            expect(registered).to_have_attribute('max', '3')
            page.get_by_label('Dignidad', exact=True).select_option('province')
            expect(registered).to_be_hidden()
            expect(page.get_by_role('status').first).to_contain_text('Total esperado no definido')
            assert page.evaluate('document.documentElement.scrollWidth === innerWidth') and not errors, errors
            print(f'{width}px: expected denominator, evidence lifecycle, and review history passed')
            page.close()
        browser.close()


if __name__ == '__main__':
    check(sys.argv[1])
