"""Check Nangaritza's public roster and separate synthetic data store."""
import json
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def check(origin):
    roster = json.loads((Path(__file__).resolve().parents[1] / 'catalogs/nangaritza-candidacies.json').read_text())
    with sync_playwright() as playwright, playwright.chromium.launch() as browser:
        page = browser.new_page(viewport={'width': 390, 'height': 900})
        errors, external = [], []
        page.on('pageerror', lambda error: errors.append(error))
        page.on('request', lambda request: external.append(request.url)
                if not request.url.startswith((origin + '/', 'data:')) else None)
        response = page.goto(origin + '/catalogo')
        assert response.status == 200
        expect(page.locator('#capture-territory')).to_contain_text('Nangaritza, Zamora Chinchipe')
        expect(page.locator('#canton')).to_have_value('130')
        expect(page.locator('#canton option')).to_have_count(1)
        expect(page.locator('#contest option[value="province"]')).to_have_count(0)
        expect(page.locator('#parish option')).to_have_count(5)
        expect(page.locator('#board-note')).to_contain_text('4 parroquias, 8 recintos y 24 juntas')
        expect(page.get_by_role('button', name='Adjuntar acta')).to_be_disabled()
        expect(page.locator('#mayor-catalog li strong')).to_have_text([r['candidates'][0] for r in roster['mayor']])
        for kind in ('council', 'council-rural', 'parish'):
            page.locator('#contest').select_option(kind)
            for parish, rows in (roster['parish'].items() if kind == 'parish' else [(None, roster[kind])]):
                if parish:
                    page.locator('#parish').select_option(parish)
                expected = [name for row in rows for pair in row['members'] for name in pair]
                expect(page.locator('#list-entries .candidate-person strong')).to_have_text(expected)
        assert page.locator('img').count() == 0
        assert not errors and not external, (errors, external)
        key = {'process': 'DEMO-2027', 'mesa': 'DEMO-01', 'dignity': 'mayor'}
        assert page.request.get(origin + '/pilot/actas-confirmadas', params=key).status == 404
        panel = page.request.get(origin + '/pilot/panel/datos').json()
        assert {unit['canton'] for unit in panel['units']} == {'130'}
        assert {unit['status'] for unit in panel['units']} == {'missing'}
        print('Nangaritza: 164 roster positions, 4 parishes, 8 precincts, 24 boards, isolated pilot')


if __name__ == '__main__':
    check(sys.argv[1])
