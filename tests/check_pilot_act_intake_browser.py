"""Exercise guided intake against a disposable local Conteo instance."""
import sys

from playwright.sync_api import expect, sync_playwright


def check(origin):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for width in (390, 1440):
            page = browser.new_page(viewport={'width': width, 'height': 900})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            response = page.goto(origin + '/pilot/registro')
            assert response.status == 200, f'Expected guided intake page, got {response.status}'
            expect(page.get_by_role('heading', name='Registrar acta')).to_be_visible()
            act = page.get_by_label('Número de acta')
            review = page.get_by_role('button', name='Revisar datos')
            confirm = page.get_by_role('button', name='Corroborar con el acta')
            feedback = page.get_by_role('status')
            board = f'DEMO-{width}'

            def identify(number, kind):
                act.fill(number)
                page.get_by_label('Tipo de acta').select_option(kind)
                page.get_by_role('textbox', name='Mesa', exact=True).fill(board)
                page.get_by_role('button', name='Consultar registro').click()
                expect(page.get_by_label('Lista A')).to_be_visible()

            def fill_votes(a):
                for label, value in (('Lista A', a), ('Lista B', 42), ('Blancos', 0), ('Nulos', 2)):
                    page.get_by_label(label).fill(str(value))

            identify('DEMO-M03', 'mesa')
            expect(feedback).to_contain_text('Sin captura')
            review.click()
            expect(confirm).to_be_hidden()
            fill_votes(86)
            review.click()
            expect(page.locator('#review')).to_contain_text(board)
            confirm.click()
            expect(feedback).to_contain_text('Captura registrada')
            assert page.locator('input[type=file]').count() == 0

            page.reload()
            identify('DEMO-J04', 'junta')
            expect(feedback).to_contain_text('Ya existe una captura')
            fill_votes(95)
            review.click()
            expect(page.locator('#review')).to_contain_text('86')
            expect(page.locator('#review')).to_contain_text('95')
            confirm.click()
            expect(feedback).to_contain_text('Diferencia guardada para revisión')
            ledger = page.request.get(origin + '/pilot/actas-confirmadas', params={
                'process': 'DEMO-2027', 'mesa': board, 'dignity': 'mayor'}).json()
            assert ledger['canonical']['votes']['options']['DEMO-A'] == 86
            assert [o['status'] for o in ledger['observations']] == ['disputed']
            assert page.evaluate('document.documentElement.scrollWidth === innerWidth') and not errors, errors
            print(f'{width}px: local JSON registration and discrepancy passed')
            page.close()
        browser.close()


if __name__ == '__main__':
    check(sys.argv[1])
