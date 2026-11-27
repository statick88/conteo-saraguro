"""Check two disposable Compose instances: payload and persisted data isolation."""
import sys

from playwright.sync_api import expect, sync_playwright


def check(saraguro, macara):
    with sync_playwright() as playwright, playwright.chromium.launch() as browser:
        page = browser.new_page(viewport={'width': 390, 'height': 900})
        for origin, canton, label, foreign in (
            (saraguro, '305', 'Saraguro', 'TOMAS BUSTAMANTE'),
            (macara, '325', 'Macará', 'JAIRO MONTAÑO ARMIJOS'),
        ):
            errors, external = [], []
            page.on('pageerror', lambda error: errors.append(error))
            page.on('request', lambda request: external.append(request.url)
                    if not request.url.startswith((saraguro + '/', macara + '/', 'data:')) else None)
            response = page.goto(origin + '/catalogo')
            assert response.status == 200, f'{label}: catalog HTTP {response.status}'
            html = response.text()
            assert foreign not in html and 'KELVIN SIGCHO' not in html
            expect(page.locator('#canton option')).to_have_count(1)
            expect(page.locator('#canton')).to_have_value(canton)
            expect(page.locator('#canton')).to_be_disabled()
            assert page.locator('#contest option').evaluate_all('items=>items.map(x=>x.value)') == [
                'mayor', 'parish', 'council', 'council-rural']
            expect(page.get_by_role('button', name='Adjuntar acta')).to_be_disabled()
            if canton == '325':
                page.locator('#contest').select_option('council')
                expect(page.locator('img[alt="Retrato de TOMAS BUSTAMANTE"]')).to_be_visible()
            page.goto(origin + '/pilot/registro')
            expect(page.locator('#dignity option[value="province"]')).to_have_count(0)
            page.goto(origin + '/pilot/panel')
            expect(page.locator('#dignity option[value="province"]')).to_have_count(0)
            assert page.locator('#canton option').evaluate_all('items=>items.map(x=>x.value)') == ['', canton]
            panel = page.request.get(origin + '/pilot/panel/datos').json()
            assert {unit['canton'] for unit in panel['units']} == {canton}
            assert {unit['dignity'] for unit in panel['units']} == {'mayor', 'council', 'council-rural', 'parish'}
            assert not errors and not external, (errors, external)
        key = {'process': 'DEMO-2027', 'mesa': 'DEMO-01', 'dignity': 'mayor'}
        body = {**key, 'act': 'DEMO-ISOLATION', 'kind': 'mesa', 'confirmed': True,
                'votes': {'options': {'DEMO-A': 4}, 'blanks': 0, 'nulls': 0}}
        endpoint = '/pilot/actas-confirmadas'
        assert page.request.post(saraguro + endpoint, data=body).status == 201
        assert page.request.get(saraguro + endpoint, params=key).status == 200
        assert page.request.get(macara + endpoint, params=key).status == 404
        for origin in (saraguro, macara):
            for invalid in (dict(body, dignity='province'), dict(body, mesa='DEMO-UNKNOWN'), dict(body, process='140')):
                response = page.request.post(origin + endpoint, data=invalid)
                assert response.status == 400 and response.json() == {'status': 'invalid'}
        print('Saraguro and Macará: exact canton payloads, scoped pilot, no cross-instance records')


if __name__ == '__main__':
    check(*sys.argv[1:])
