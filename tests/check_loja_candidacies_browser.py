from base64 import b64decode
from hashlib import sha256
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

PARISH_COUNTS = {'4475': 4, '975': 5, '1135': 5, '1405': 3, '1840': 5, '2325': 7,
                 '1780': 4, '3555': 1, '4540': 3, '3770': 3, '3970': 4, '4235': 4, '4280': 5}


def check(url):
    root = Path(__file__).resolve().parents[1]
    media = json.loads((root / 'catalogs/prefecture-media/manifest.json').read_text(encoding='utf-8'))
    council_media = json.loads((root / 'catalogs/saraguro-council-media/manifest.json').read_text(encoding='utf-8'))
    parish_media = json.loads((root / 'catalogs/saraguro-parish-media/manifest.json').read_text(encoding='utf-8'))
    origin = urlsplit(url).netloc
    with sync_playwright() as playwright, playwright.chromium.launch() as browser:
        for width in (390, 1440):
            page = browser.new_page(viewport={'width': width, 'height': 900})
            errors, requests = [], []
            page.on('pageerror', lambda error: errors.append(error))
            page.on('request', lambda request: requests.append(request.url))
            page.goto(url, timeout=12000)
            canton = page.get_by_label('Cantón', exact=True)
            dignity = page.get_by_label('Dignidad', exact=True)
            parish = page.get_by_label('Parroquia', exact=True)
            district = page.get_by_label('Circunscripción urbana', exact=True)
            records = page.locator('#list-entries > li')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(4)
            for choice, panel in [('mayor', '#mayor-catalog'), ('province', '#province-catalog'),
                                  ('council', '#list-catalog'), ('parish', '#list-catalog')]:
                dignity.select_option(choice)
                if choice == 'parish':
                    parish.select_option(next(entry['parish'] for entry in parish_media['records']
                                              if entry['portraits']), timeout=3000)
                layout = page.locator(f'{panel} img').evaluate_all("""images => images.map(img => {
                    const row = img.closest('.candidate-person');
                    const name = row?.querySelector('strong');
                    return !!name && name.textContent === img.alt.slice('Retrato de '.length)
                        && img.getBoundingClientRect().right <= name.getBoundingClientRect().left;
                })""")
                assert layout and all(layout), (choice, width, layout)
            assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
            dignity.select_option('mayor')
            canton.select_option('300')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(8, timeout=1500)
            expect(page.get_by_text('JAIRO MONTAÑO ARMIJOS', exact=True)).to_have_count(0)
            dignity.select_option('council-rural')
            expect(records).to_have_count(7)
            dignity.select_option('council')
            expect(district).to_be_visible()
            expect(district).to_have_value('')
            expect(records).to_have_count(0)
            for key, count in [('1', 6), ('2', 8)]:
                district.select_option(key)
                expect(records).to_have_count(count)
            dignity.select_option('parish')
            expect(district).to_be_hidden()
            for code, count in PARISH_COUNTS.items():
                parish.select_option(code)
                expect(records).to_have_count(count)
                expect(page.locator('#list-entries > li ul > li')).to_have_count(count * 5)
            canton.select_option('311')
            dignity.select_option('mayor')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(6, timeout=1500)
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026', timeout=1500)
            dignity.select_option('council')
            expect(district).to_be_hidden()
            expect(records).to_have_count(3)
            expect(records.locator('ul > li')).to_have_count(12)
            dignity.select_option('council-rural')
            expect(records).to_have_count(3)
            expect(records.locator('ul > li')).to_have_count(3)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            parish.select_option('2120')
            expect(records).to_have_count(3)
            expect(records.locator('ul > li')).to_have_count(15)
            expect(page.locator('#list-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            parish.select_option('6730')
            expect(records).to_have_count(0)
            canton.select_option('740')
            dignity.select_option('mayor')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(6, timeout=1500)
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            dignity.select_option('council')
            expect(district).to_be_hidden()
            expect(records).to_have_count(5)
            expect(records.locator('ul > li')).to_have_count(15)
            dignity.select_option('council-rural')
            expect(records).to_have_count(4)
            expect(records.locator('ul > li')).to_have_count(8)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            for code, count in [('360', 4), ('3345', 5), ('6260', 0)]:
                parish.select_option(code)
                expect(records).to_have_count(count)
                expect(records.locator('ul > li')).to_have_count(count * 5)
            canton.select_option('345')
            dignity.select_option('mayor')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(6, timeout=1500)
            expect(page.locator('#mayor-catalog ol > li').first).to_have_attribute('data-cne-record', '11061')
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            dignity.select_option('council')
            expect(district).to_be_hidden()
            expect(records).to_have_count(3)
            expect(records.locator('ul > li')).to_have_count(9)
            dignity.select_option('council-rural')
            expect(records).to_have_count(3)
            expect(records.locator('ul > li')).to_have_count(6)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            for code, first_record in [('2575', '11054'), ('3935', '11074')]:
                parish.select_option(code)
                expect(records).to_have_count(5)
                expect(records.first).to_have_attribute('data-cne-record', first_record)
                expect(records.locator('ul > li')).to_have_count(25)
            parish.select_option('6120')
            expect(records).to_have_count(0)
            canton.select_option('730')
            dignity.select_option('mayor')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(9, timeout=1500)
            expect(page.locator('#mayor-catalog ol > li').first).to_have_attribute('data-cne-record', '11138')
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            dignity.select_option('council')
            expect(district).to_be_hidden()
            expect(records).to_have_count(7)
            expect(records.locator('ul > li')).to_have_count(14)
            expect(page.locator('[data-cne-record="10802"]')).to_contain_text('MOVIMIENTO ACCIÓN REGIONAL POR LA EQUIDAD, ARE')
            dignity.select_option('council-rural')
            expect(records).to_have_count(6)
            expect(records.locator('ul > li')).to_have_count(18)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            for code, count, first_record in [('1035', 4, '730'), ('835', 4, '2056'), ('4545', 6, '5238')]:
                parish.select_option(code)
                expect(records).to_have_count(count)
                expect(records.first).to_have_attribute('data-cne-record', first_record)
                expect(records.locator('ul > li')).to_have_count(count * 5)
            parish.select_option('5810')
            expect(records).to_have_count(0)
            canton.select_option('315')
            dignity.select_option('mayor')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(6, timeout=1500)
            expect(page.locator('#mayor-catalog ol > li').first).to_have_attribute('data-cne-record', '9801')
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            dignity.select_option('council')
            expect(district).to_be_hidden()
            expect(records).to_have_count(4)
            expect(records.locator('ul > li')).to_have_count(8)
            dignity.select_option('council-rural')
            expect(records).to_have_count(4)
            expect(records.locator('ul > li')).to_have_count(12)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            for code, count, first_record in [('695', 4, '9800'), ('3255', 5, '9859'),
                                               ('3535', 4, '9975'), ('1495', 4, '12266')]:
                parish.select_option(code)
                expect(records).to_have_count(count)
                expect(records.first).to_have_attribute('data-cne-record', first_record)
                expect(records.locator('ul > li')).to_have_count(count * 5)
            parish.select_option('5195')
            expect(records).to_have_count(0)
            canton.select_option('815')
            dignity.select_option('mayor')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(6, timeout=1500)
            expect(page.locator('#mayor-catalog ol > li').first).to_have_attribute('data-cne-record', '11900')
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            dignity.select_option('council')
            expect(district).to_be_hidden()
            expect(records).to_have_count(3)
            expect(records.locator('ul > li')).to_have_count(9)
            dignity.select_option('council-rural')
            expect(records).to_have_count(3)
            expect(records.locator('ul > li')).to_have_count(6)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            for code, first_record in [('1450', '7334'), ('385', '8665'), ('1180', '9753'), ('3755', '7663')]:
                parish.select_option(code)
                expect(records).to_have_count(4)
                expect(records.first).to_have_attribute('data-cne-record', first_record)
                expect(records.locator('ul > li')).to_have_count(20)
            parish.select_option('6530')
            expect(records).to_have_count(0)
            canton.select_option('335')
            dignity.select_option('mayor')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(4, timeout=1500)
            expect(page.locator('#mayor-catalog ol > li').first).to_have_attribute('data-cne-record', '10065')
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            dignity.select_option('council')
            expect(district).to_be_hidden()
            expect(records).to_have_count(4)
            expect(records.locator('ul > li')).to_have_count(4)
            dignity.select_option('council-rural')
            expect(records).to_have_count(4)
            expect(records.locator('ul > li')).to_have_count(16)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            for code, count, first_record in [('825', 3, '12161'), ('2520', 3, '7914'),
                                               ('3045', 3, '10072'), ('3270', 2, '12313')]:
                parish.select_option(code)
                expect(records).to_have_count(count)
                expect(records.first).to_have_attribute('data-cne-record', first_record)
                expect(records.locator('ul > li')).to_have_count(count * 5)
            parish.select_option('5400')
            expect(records).to_have_count(0)
            canton.select_option('325')
            dignity.select_option('mayor')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(5, timeout=1500)
            expect(page.locator('#mayor-catalog ol > li').first).to_have_attribute('data-cne-record', '11065')
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            dignity.select_option('council')
            expect(district).to_be_hidden()
            expect(records).to_have_count(2)
            expect(records.locator('ul > li')).to_have_count(8)
            dignity.select_option('council-rural')
            expect(records).to_have_count(3)
            expect(records.locator('ul > li')).to_have_count(3)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            for code, first_record in [('2085', '4452'), ('2145', '4202'), ('3265', '4784')]:
                parish.select_option(code)
                expect(records).to_have_count(4)
                expect(records.first).to_have_attribute('data-cne-record', first_record)
                expect(records.locator('ul > li')).to_have_count(20)
            for code in ('5385', '5680'):
                parish.select_option(code)
                expect(records).to_have_count(0)
            parish.select_option('3265')
            expect(records).to_have_count(4)
            canton.select_option('290')
            dignity.select_option('mayor')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(7, timeout=1500)
            expect(page.locator('#mayor-catalog ol > li').first).to_have_attribute('data-cne-record', '11111')
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            dignity.select_option('council')
            expect(district).to_be_hidden()
            expect(records).to_have_count(5)
            expect(records.locator('ul > li')).to_have_count(20)
            dignity.select_option('council-rural')
            expect(records).to_have_count(4)
            expect(records.locator('ul > li')).to_have_count(4)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            for code in ('5270', '6825'):
                parish.select_option(code)
                expect(records).to_have_count(0)
            for code, count, first_record in [('1200', 4, '11348'), ('1480', 4, '4279'),
                                               ('3610', 4, '11932'), ('4455', 3, '7892')]:
                parish.select_option(code)
                expect(records).to_have_count(count)
                expect(records.first).to_have_attribute('data-cne-record', first_record)
                expect(records.locator('ul > li')).to_have_count(count * 5)
            canton.select_option('295')
            dignity.select_option('mayor')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(5, timeout=1500)
            expect(page.locator('#mayor-catalog ol > li').first).to_have_attribute('data-cne-record', '11783')
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            dignity.select_option('council')
            expect(district).to_be_hidden()
            expect(records).to_have_count(2)
            expect(records.locator('ul > li')).to_have_count(4)
            dignity.select_option('council-rural')
            expect(records).to_have_count(2)
            expect(records.locator('ul > li')).to_have_count(6)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            parish.select_option('6320')
            expect(records).to_have_count(0)
            for code, count, first in [('2000', 2, '7515'), ('4605', 2, '7840'), ('290', 3, '12158'),
                                       ('280', 2, '7781'), ('550', 3, '7376'), ('2710', 3, '12152')]:
                parish.select_option(code)
                expect(records).to_have_count(count)
                expect(records.first).to_have_attribute('data-cne-record', first)
                expect(records.locator('ul > li')).to_have_count(count * 5)
            canton.select_option('330')
            dignity.select_option('mayor')
            expect(page.locator('#mayor-catalog ol > li')).to_have_count(6, timeout=1500)
            expect(page.locator('#mayor-catalog ol > li').first).to_have_attribute('data-cne-record', '9340')
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            dignity.select_option('council')
            expect(district).to_be_hidden()
            expect(records).to_have_count(3)
            expect(records.locator('ul > li')).to_have_count(9)
            dignity.select_option('council-rural')
            expect(records).to_have_count(3)
            expect(records.locator('ul > li')).to_have_count(6)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            parish.select_option('5005')
            expect(records).to_have_count(0)
            for code, count, first in [('565', 3, '9797'), ('270', 4, '9508'), ('1155', 3, '10708'),
                                       ('2405', 3, '10712'), ('4210', 4, '9765')]:
                parish.select_option(code)
                expect(records).to_have_count(count)
                expect(records.first).to_have_attribute('data-cne-record', first)
                expect(records.locator('ul > li')).to_have_count(count * 5)
            canton.select_option('340')
            dignity.select_option('mayor')
            mayors = page.locator('#mayor-catalog ol > li')
            expect(mayors).to_have_count(5, timeout=1500)
            assert mayors.evaluate_all('(rows) => rows.map(row => row.dataset.cneRecord)') == [
                '9310', '6174', '7034', '9812', '10979']
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            for contest, ids, members in [('council', ['9318', '7037'], 2),
                                          ('council-rural', ['3080', '7043'], 8)]:
                dignity.select_option(contest)
                expect(district).to_be_hidden()
                expect(records).to_have_count(2)
                assert records.evaluate_all('(rows) => rows.map(row => row.dataset.cneRecord)') == ids
                expect(records.locator('ul > li')).to_have_count(members)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            parish.select_option('5020')
            expect(records).to_have_count(0)
            for code, count, first in [('4460', 3, '9525'), ('320', 4, '9324'), ('1645', 4, '9368'),
                                       ('790', 3, '9390'), ('1845', 3, '9475'), ('3765', 4, '9506')]:
                parish.select_option(code)
                expect(records).to_have_count(count)
                expect(records.first).to_have_attribute('data-cne-record', first)
                expect(records.locator('ul > li')).to_have_count(count * 5)
            canton.select_option('320')
            dignity.select_option('mayor')
            mayors = page.locator('#mayor-catalog ol > li')
            expect(mayors).to_have_count(3, timeout=1500)
            expect(mayors.first).to_have_attribute('data-cne-record', '5548')
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            for contest, first, members in [('council', '5534', 12), ('council-rural', '5734', 3)]:
                dignity.select_option(contest)
                expect(district).to_be_hidden()
                expect(records).to_have_count(3)
                expect(records.first).to_have_attribute('data-cne-record', first)
                expect(records.locator('ul > li')).to_have_count(members)
            dignity.select_option('parish')
            expect(records).to_have_count(0)
            for code in ('5175', '5240', '6025'):
                parish.select_option(code)
                expect(records).to_have_count(0)
            for code, count, first in [('590', 4, '11589'), ('1230', 4, '2417'),
                                       ('1550', 3, '5900'), ('4150', 2, '5895')]:
                parish.select_option(code)
                expect(records).to_have_count(count)
                expect(records.first).to_have_attribute('data-cne-record', first)
                expect(records.locator('ul > li')).to_have_count(count * 5)
            canton.select_option('310')
            expect(parish).to_have_value('')
            expect(records).to_have_count(0)
            dignity.select_option('mayor')
            expect(mayors).to_have_count(6, timeout=1500)
            expect(mayors.first).to_have_attribute('data-cne-record', '8940')
            expect(page.locator('#mayor-catalog .steps')).to_contain_text('24 de noviembre de 2026')
            for contest, count, first, members in [('council', 4, '9198', 12), ('council-rural', 5, '9301', 10)]:
                dignity.select_option(contest)
                expect(district).to_be_hidden()
                expect(records).to_have_count(count)
                expect(records.first).to_have_attribute('data-cne-record', first)
                expect(records.locator('ul > li')).to_have_count(members)
            dignity.select_option('parish')
            for code in ('5180', '5595'):
                parish.select_option(code)
                expect(records).to_have_count(0)
            for code, count, first in [('485', 5, '9279'), ('995', 3, '9611'), ('1380', 3, '9513'),
                                       ('2140', 4, '9665'), ('2630', 4, '9619'), ('545', 5, '9221'),
                                       ('1000', 4, '9297')]:
                parish.select_option(code)
                expect(records).to_have_count(count)
                expect(records.first).to_have_attribute('data-cne-record', first)
                expect(records.locator('ul > li')).to_have_count(count * 5)
            canton.select_option('305')
            expect(parish).to_have_value('')
            expect(records).to_have_count(0)
            dignity.select_option('mayor')
            canton_ids = canton.locator('option').evaluate_all('(options) => options.map(option => option.value)')
            assert len(set(canton_ids)) == len(canton_ids) == 16
            for canton_id in canton_ids:
                canton.select_option(canton_id)
                expect(mayors.first).to_be_visible()
            canton.select_option('305')
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                scope = [entry for entry in council_media['records'] if entry['scope'] == kind]
                expect(records.locator('img')).to_have_count(sum(len(entry['portraits']) for entry in scope), timeout=1600)
                for entry in scope:
                    row = records.locator(f'img').and_(page.locator(f'li[data-cne-record="{entry["id"]}"] img'))
                    expect(row).to_have_count(len(entry['portraits']))
                    for portrait in entry['portraits']:
                        photo = row.and_(page.get_by_alt_text(f'Retrato de {portrait["name"]}', exact=True))
                        expect(photo).to_have_count(1)
                        expect(photo).to_have_attribute('data-role', portrait['role'])
                        expect(photo).to_have_attribute('data-rank', str(portrait['rank']))
                        source = photo.get_attribute('src')
                        assert source.startswith('data:image/jpeg;base64,')
                        assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            dignity.select_option('mayor')
            mayor_media = json.loads((root / 'catalogs/saraguro-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(4, timeout=1600)
            for entry in mayor_media['records']:
                portrait = entry['portraits'][0]
                image = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"] img')
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('300')
            dignity.select_option('mayor')
            loja_media = json.loads((root / 'catalogs/loja-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(8, timeout=1600)
            for entry in loja_media['records']:
                portrait = entry['portraits'][0]
                image = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"] img')
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('311')
            dignity.select_option('mayor')
            olmedo_media = json.loads((root / 'catalogs/olmedo-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(6, timeout=1600)
            for entry in olmedo_media['records']:
                row = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"]')
                image = row.locator('img')
                if not entry['portraits']:
                    expect(row.locator('strong')).to_have_text(entry['missing'][0]['name'])
                    expect(image).to_have_count(0)
                    continue
                portrait, = entry['portraits']
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('740')
            dignity.select_option('mayor')
            quilanga_media = json.loads((root / 'catalogs/quilanga-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(6, timeout=1600)
            for entry in quilanga_media['records']:
                portrait, = entry['portraits']
                image = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"] img')
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('320')
            dignity.select_option('mayor')
            calvas_media = json.loads((root / 'catalogs/calvas-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(3, timeout=1600)
            for entry in calvas_media['records']:
                portrait, = entry['portraits']
                image = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"] img')
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('310')
            dignity.select_option('mayor')
            paltas_media = json.loads((root / 'catalogs/paltas-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(5, timeout=1600)
            for entry in paltas_media['records']:
                row = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"]')
                image = row.locator('img')
                if not entry['portraits']:
                    expect(row.locator('strong')).to_have_text(entry['missing'][0]['name'])
                    expect(image).to_have_count(0)
                    continue
                portrait, = entry['portraits']
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('290')
            dignity.select_option('mayor')
            catamayo_media = json.loads((root / 'catalogs/catamayo-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(7, timeout=1600)
            for entry in catamayo_media['records']:
                portrait, = entry['portraits']
                image = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"] img')
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('340')
            dignity.select_option('mayor')
            espindola_media = json.loads((root / 'catalogs/espindola-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(3, timeout=1600)
            for entry in espindola_media['records']:
                row = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"]')
                image = row.locator('img')
                if not entry['portraits']:
                    expect(row.locator('strong')).to_have_text(entry['missing'][0]['name'])
                    expect(image).to_have_count(0)
                    continue
                portrait, = entry['portraits']
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('325')
            dignity.select_option('mayor')
            macara_media = json.loads((root / 'catalogs/macara-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(1, timeout=1600)
            for entry in macara_media['records']:
                row = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"]')
                image = row.locator('img')
                if not entry['portraits']:
                    expect(row.locator('strong')).to_have_text(entry['missing'][0]['name'])
                    expect(image).to_have_count(0)
                    continue
                portrait, = entry['portraits']
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('315')
            dignity.select_option('mayor')
            celica_media = json.loads((root / 'catalogs/celica-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(6, timeout=1600)
            for entry in celica_media['records']:
                row = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"]')
                image = row.locator('img')
                if not entry['portraits']:
                    expect(row.locator('strong')).to_have_text(entry['missing'][0]['name'])
                    expect(image).to_have_count(0)
                    continue
                portrait, = entry['portraits']
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('815')
            dignity.select_option('mayor')
            chaguarpamba_media = json.loads((root / 'catalogs/chaguarpamba-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(6, timeout=1600)
            for entry in chaguarpamba_media['records']:
                row = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"]')
                image = row.locator('img')
                if not entry['portraits']:
                    expect(row.locator('strong')).to_have_text(entry['missing'][0]['name'])
                    expect(image).to_have_count(0)
                    continue
                portrait, = entry['portraits']
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('335')
            dignity.select_option('mayor')
            gonzanama_media = json.loads((root / 'catalogs/gonzanama-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(4, timeout=1600)
            for entry in gonzanama_media['records']:
                row = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"]')
                image = row.locator('img')
                if not entry['portraits']:
                    expect(row.locator('strong')).to_have_text(entry['missing'][0]['name'])
                    expect(image).to_have_count(0)
                    continue
                portrait, = entry['portraits']
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('730')
            dignity.select_option('mayor')
            pindal_media = json.loads((root / 'catalogs/pindal-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(9, timeout=1600)
            for entry in pindal_media['records']:
                row = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"]')
                image = row.locator('img')
                if not entry['portraits']:
                    expect(row.locator('strong')).to_have_text(entry['missing'][0]['name'])
                    expect(image).to_have_count(0)
                    continue
                portrait, = entry['portraits']
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('330')
            dignity.select_option('mayor')
            puyango_media = json.loads((root / 'catalogs/puyango-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(6, timeout=1600)
            for entry in puyango_media['records']:
                row = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"]')
                image = row.locator('img')
                if not entry['portraits']:
                    expect(row.locator('strong')).to_have_text(entry['missing'][0]['name'])
                    expect(image).to_have_count(0)
                    continue
                portrait, = entry['portraits']
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('345')
            dignity.select_option('mayor')
            sozoranga_media = json.loads((root / 'catalogs/sozoranga-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(5, timeout=1600)
            for entry in sozoranga_media['records']:
                row = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"]')
                image = row.locator('img')
                if not entry['portraits']:
                    expect(row.locator('strong')).to_have_text(entry['missing'][0]['name'])
                    expect(image).to_have_count(0)
                    continue
                portrait, = entry['portraits']
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('295')
            dignity.select_option('mayor')
            zapotillo_media = json.loads((root / 'catalogs/zapotillo-mayor-media/manifest.json').read_text())
            expect(mayors.locator('img')).to_have_count(5, timeout=1600)
            for entry in zapotillo_media['records']:
                row = page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"]')
                image = row.locator('img')
                if not entry['portraits']:
                    expect(row.locator('strong')).to_have_text(entry['missing'][0]['name'])
                    expect(image).to_have_count(0)
                    continue
                portrait, = entry['portraits']
                expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                source = image.get_attribute('src')
                assert source.startswith('data:image/jpeg;base64,')
                assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            canton.select_option('305')
            dignity.select_option('mayor')
            expect(mayors.locator('img')).to_have_count(4)
            for entry in zapotillo_media['records']:
                expect(page.locator(f'#mayor-catalog [data-cne-record="{entry["id"]}"]')).to_have_count(0)
            dignity.select_option('parish')
            for parish_id in {entry['parish'] for entry in parish_media['records']}:
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in parish_media['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all('''imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord,
                    img.dataset.rank, img.dataset.role, img.alt, img.src])''')
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('300')
            loja_council = json.loads((root / 'catalogs/loja-council-media/manifest.json').read_text())
            for kind, district_id in [('council', '1'), ('council', '2'), ('council-rural', None)]:
                dignity.select_option(kind)
                if district_id:
                    district.select_option(district_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in loja_council['records'] if (entry['scope'], entry['district']) == (kind, district_id)
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            dignity.select_option('parish')
            loja_parish = json.loads((root / 'catalogs/loja-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in loja_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in loja_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('311')
            dignity.select_option('parish')
            olmedo_parish = json.loads((root / 'catalogs/olmedo-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in olmedo_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in olmedo_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            olmedo_council = json.loads((root / 'catalogs/olmedo-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in olmedo_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('740')
            dignity.select_option('parish')
            quilanga_parish = json.loads((root / 'catalogs/quilanga-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in quilanga_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in quilanga_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            quilanga_council = json.loads((root / 'catalogs/quilanga-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in quilanga_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('320')
            dignity.select_option('parish')
            calvas_parish = json.loads((root / 'catalogs/calvas-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in calvas_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in calvas_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            calvas_council = json.loads((root / 'catalogs/calvas-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in calvas_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('310')
            dignity.select_option('parish')
            paltas_parish = json.loads((root / 'catalogs/paltas-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in paltas_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in paltas_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            paltas_council = json.loads((root / 'catalogs/paltas-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in paltas_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('290')
            dignity.select_option('parish')
            catamayo_parish = json.loads((root / 'catalogs/catamayo-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in catamayo_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in catamayo_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            catamayo_council = json.loads((root / 'catalogs/catamayo-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in catamayo_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('325')
            dignity.select_option('parish')
            macara_parish = json.loads((root / 'catalogs/macara-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in macara_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in macara_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('315')
            dignity.select_option('parish')
            celica_parish = json.loads((root / 'catalogs/celica-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in celica_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in celica_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('815')
            dignity.select_option('parish')
            chaguarpamba_parish = json.loads((root / 'catalogs/chaguarpamba-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in chaguarpamba_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in chaguarpamba_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('335')
            dignity.select_option('parish')
            gonzanama_parish = json.loads((root / 'catalogs/gonzanama-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in gonzanama_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in gonzanama_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('730')
            dignity.select_option('parish')
            pindal_parish = json.loads((root / 'catalogs/pindal-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in pindal_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in pindal_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('330')
            dignity.select_option('parish')
            puyango_parish = json.loads((root / 'catalogs/puyango-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in puyango_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in puyango_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('345')
            dignity.select_option('parish')
            sozoranga_parish = json.loads((root / 'catalogs/sozoranga-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in sozoranga_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in sozoranga_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('295')
            dignity.select_option('parish')
            zapotillo_parish = json.loads((root / 'catalogs/zapotillo-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in zapotillo_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in zapotillo_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('340')
            dignity.select_option('parish')
            espindola_parish = json.loads((root / 'catalogs/espindola-parish-media/manifest.json').read_text())
            for parish_id in sorted({entry['parish'] for entry in espindola_parish['records']}):
                parish.select_option(parish_id)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in espindola_parish['records'] if entry['parish'] == parish_id
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            espindola_council = json.loads((root / 'catalogs/espindola-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in espindola_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('315')
            celica_council = json.loads((root / 'catalogs/celica-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in celica_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('815')
            chaguarpamba_council = json.loads((root / 'catalogs/chaguarpamba-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in chaguarpamba_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('335')
            gonzanama_council = json.loads((root / 'catalogs/gonzanama-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in gonzanama_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('730')
            pindal_council = json.loads((root / 'catalogs/pindal-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in pindal_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('330')
            puyango_council = json.loads((root / 'catalogs/puyango-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in puyango_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('345')
            sozoranga_council = json.loads((root / 'catalogs/sozoranga-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in sozoranga_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('295')
            zapotillo_council = json.loads((root / 'catalogs/zapotillo-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in zapotillo_council['records'] if entry['scope'] == kind
                            for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected), timeout=1600)
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            canton.select_option('325')
            macara_council = json.loads((root / 'catalogs/macara-council-media/manifest.json').read_text())
            for kind in ('council', 'council-rural'):
                dignity.select_option(kind)
                expected = {(entry['id'], str(photo['rank']), photo['role'], f'Retrato de {photo["name"]}', photo['sha256'])
                            for entry in macara_council['records'] if entry['scope'] == kind for photo in entry['portraits']}
                images = records.locator('img')
                expect(images).to_have_count(len(expected))
                actual = images.evaluate_all("imgs => imgs.map(img => [img.closest('[data-cne-record]').dataset.cneRecord, img.dataset.rank, img.dataset.role, img.alt, img.src])")
                assert all(src.startswith('data:image/jpeg;base64,') for *_, src in actual)
                assert {(rid, rank, role, alt, sha256(b64decode(src.split(',', 1)[1], validate=True)).hexdigest())
                        for rid, rank, role, alt, src in actual} == expected
            dignity.select_option('council')
            tomas = page.locator('#list-entries > [data-cne-record="11102"] img[data-rank="2"][data-role="principal"]')
            expect(tomas).to_have_attribute('alt', 'Retrato de TOMAS BUSTAMANTE')
            dignity.select_option('province')
            expect(page.locator('#province-catalog ol > li')).to_have_count(4)
            expect(page.locator('#province-catalog img')).to_have_count(8, timeout=1600)
            for entry in media['records']:
                photos = page.locator(f'#province-catalog li[data-cne-record="{entry["id"]}"] img')
                expect(photos).to_have_count(2)
                for image, portrait in zip(photos.all(), entry['portraits'], strict=True):
                    expect(image).to_have_attribute('alt', f'Retrato de {portrait["name"]}')
                    assert image.evaluate('img => img.decode().then(() => img.naturalWidth > 0)')
                    source = image.get_attribute('src')
                    assert source.startswith('data:image/jpeg;base64,')
                    assert sha256(b64decode(source.split(',', 1)[1], validate=True)).hexdigest() == portrait['sha256']
            expect(page.locator('#mayor-catalog img, #list-catalog img')).to_have_count(0)
            assert all(urlsplit(request).netloc == origin for request in requests
                       if urlsplit(request).scheme in ('http', 'https')), requests
            expect(page.get_by_role('button', name='Adjuntar acta')).to_be_disabled()
            assert not errors, errors
            assert page.evaluate('document.documentElement.scrollWidth === innerWidth')
            print(f'{width}px: province-wide mayor coverage, local contest scopes and canton isolation passed')


if __name__ == '__main__':
    if len(sys.argv) > 1:
        check(sys.argv[1])
    else:
        root = Path(__file__).resolve().parents[1]
        with TemporaryDirectory() as directory:
            asset = Path(directory) / 'loja.html'
            asset.write_bytes(subprocess.check_output([sys.executable, root / 'catalog_page.py']))
            check(asset.as_uri())
