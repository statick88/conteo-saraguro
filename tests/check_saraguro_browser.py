"""Check the disposable Saraguro Compose installation stays canton-scoped."""
import sys

from playwright.sync_api import expect, sync_playwright


def check(origin):
    with sync_playwright() as playwright, playwright.chromium.launch() as browser:
        page = browser.new_page(viewport={'width': 390, 'height': 900})
        errors, external = [], []
        page.on('pageerror', lambda error: errors.append(error))
        page.on('request', lambda request: external.append(request.url)
                if not request.url.startswith((origin + '/', 'data:')) else None)
        response = page.goto(origin + '/catalogo')
        assert response.status == 200, f'Saraguro: catalog HTTP {response.status}'
        html = response.text()
        assert 'TOMAS BUSTAMANTE' not in html and 'KELVIN SIGCHO' not in html
        expect(page.locator('#canton option')).to_have_count(1)
        expect(page.locator('#canton')).to_have_value('305')
        expect(page.locator('#canton')).to_be_disabled()
        assert page.locator('#contest option').evaluate_all('items=>items.map(x=>x.value)') == [
            'mayor', 'parish', 'council', 'council-rural']
        expect(page.get_by_role('button', name='Adjuntar acta')).to_be_disabled()
        page.goto(origin + '/pilot/registro')
        expect(page.locator('#dignity option[value="province"]')).to_have_count(0)
        page.goto(origin + '/pilot/panel')
        expect(page.locator('#dignity option[value="province"]')).to_have_count(0)
        expect(page.get_by_text('Nivel cantonal · Saraguro')).to_be_visible()
        assert page.locator('#canton option').evaluate_all('items=>items.map(x=>x.value)') == ['', '305']
        panel = page.request.get(origin + '/pilot/panel/datos').json()
        assert {unit['canton'] for unit in panel['units']} == {'305'}
        assert {unit['dignity'] for unit in panel['units']} == {
            'mayor', 'council', 'council-rural', 'parish'}
        key = {'process': 'DEMO-2027', 'mesa': 'DEMO-01', 'dignity': 'mayor'}
        body = {**key, 'act': 'DEMO-SARAGURO', 'kind': 'mesa', 'confirmed': True,
                'votes': {'options': {'DEMO-A': 4}, 'blanks': 0, 'nulls': 0}}
        endpoint = '/pilot/actas-confirmadas'
        assert page.request.post(origin + endpoint, data=body).status == 201
        assert page.request.get(origin + endpoint, params=key).status == 200
        for invalid in (dict(body, dignity='province'), dict(body, mesa='DEMO-UNKNOWN')):
            response = page.request.post(origin + endpoint, data=invalid)
            assert response.status == 400 and response.json() == {'status': 'invalid'}
        assert not errors and not external, (errors, external)
        print('Saraguro: exact canton payload and scoped synthetic pilot')


if __name__ == '__main__':
    check(*sys.argv[1:])
