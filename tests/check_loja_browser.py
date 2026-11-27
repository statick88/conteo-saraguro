import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import expect, sync_playwright


def check(url):
    with sync_playwright() as p, p.chromium.launch() as browser:
        for width in (390, 1440):
            page = browser.new_page(viewport={'width': width, 'height': 900})
            page.goto(url, timeout=12000)
            canton = page.get_by_label('Cantón', exact=True)
            expect(canton).to_have_value('305', timeout=1500)
            assert canton.locator('option').count() == 16
            assert page.get_by_text('JAIRO MONTAÑO ARMIJOS', exact=True).is_visible()
            page.get_by_label('Parroquia', exact=True).select_option('3340')
            page.locator('#precinct').select_option('2903')
            page.locator('#board').select_option('2903:F:1')
            canton.select_option('290')
            for field in ('parish', 'precinct', 'board'):
                assert page.locator('#'+field).input_value() == ''
            expect(page.locator('#board')).to_be_disabled()
            expect(page.get_by_text('JAIRO MONTAÑO ARMIJOS', exact=True)).to_be_hidden()
            page.get_by_label('Dignidad').select_option('province')
            expect(page.get_by_text('KELVIN SIGCHO', exact=True)).to_be_visible()
            page.get_by_label('Dignidad').select_option('parish')
            expect(page.locator('#list-catalog')).to_be_hidden()
            assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
            assert page.get_by_role('button', name='Adjuntar acta').is_disabled()
            if width == 1440:
                def values(id):
                    return page.locator(f'#{id} option:not([value=""])').evaluate_all('(options)=>options.map(o=>o.value)')
                keys=[]; parishes=precincts=0
                for scope in values('canton'):
                    canton.select_option(scope)
                    for parish in values('parish'):
                        parishes+=1; page.locator('#parish').select_option(parish)
                        for precinct in values('precinct'):
                            precincts+=1; page.locator('#precinct').select_option(precinct); keys.extend(values('board'))
                assert (parishes,precincts,len(keys),len(set(keys)))==(104,200,1312,1312)
                assert sum(':F:' in key for key in keys)==672
            print(f'{width}px: canton reset, catalog isolation, shared prefecture and read-only state verified')
        print('All 16 cantons, 104 parishes, 200 precincts and 1,312 unique boards enumerated')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        check(sys.argv[1])
    else:
        root = Path(__file__).resolve().parents[1]
        with TemporaryDirectory() as folder:
            page_file = Path(folder) / 'loja.html'
            with page_file.open('wb') as output:
                subprocess.run([sys.executable, root / 'catalog_page.py'], stdout=output, check=True)
            check(page_file.as_uri())
