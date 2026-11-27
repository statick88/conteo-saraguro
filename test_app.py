import base64
import json
import re
import os
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch
from uuid import uuid4

import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo
from pathlib import Path
from wsgiref.util import setup_testing_defaults
from io import BytesIO

from app import create_app

PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a8wwAAAAASUVORK5CYII=')


def client(database):
    app = create_app(database)

    def request(method, path, body=b'', content_type=''):
        env = {}
        setup_testing_defaults(env)
        path, _, query = path.partition('?')
        env.update(REQUEST_METHOD=method, PATH_INFO=path, QUERY_STRING=query,
                   CONTENT_LENGTH=str(len(body)), CONTENT_TYPE=content_type)
        env['wsgi.input'] = BytesIO(body)
        response = []
        data = b''.join(app(env, lambda status, headers: response.extend([status, dict(headers)])))
        return *response, data
    return request


def upload(request, board, image=PNG):
    body = (b'--fixture\r\nContent-Disposition: form-data; name="board"\r\n\r\n' + board.encode() +
            b'\r\n--fixture\r\nContent-Disposition: form-data; name="image"; filename="act.png"\r\n'
            b'Content-Type: image/png\r\n\r\n' + image + b'\r\n--fixture--\r\n')
    return request('POST', '/captures', body, 'multipart/form-data; boundary=fixture')


class StartupTest(unittest.TestCase):
    def test_cli_requires_postgres_configuration(self):
        env = {k: v for k, v in os.environ.items() if k != 'DATABASE_URL'}
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name('app.py')),
                                  '--port', '65536'], cwd=tmp, env=env, capture_output=True, timeout=5)
            self.assertEqual((run.returncode, run.stdout, run.stderr, list(Path(tmp).iterdir())),
                             (2, b'', b'DATABASE_URL must point to PostgreSQL\n', []))


class TerritoryTest(unittest.TestCase):
    def test_directory_embeds_the_external_catalogs_without_template_tokens(self):
        with patch('app.psycopg.connect') as connect:
            connect.return_value.__enter__.return_value.execute.return_value.fetchone.return_value = (None,)
            status, _, body = client('unused-by-this-test')('GET', '/loja')
        self.assertEqual(status, '200 OK')
        root = Path(__file__).resolve().parent
        for key, filename in (('territory-data', 'loja-territory.json'),
                              ('list-data', 'loja-candidacies.json'),
                              ('loja-canton-data', 'loja-canton-300.json')):
            with self.subTest(catalog=filename):
                source = json.loads((root / 'catalogs' / filename).read_text(encoding='utf-8'))
                payload = re.search(rb'<script id="' + key.encode() + rb'" type="application/json">(.*?)</script>',
                                    body, re.DOTALL)
                self.assertIsNotNone(payload)
                self.assertEqual(json.loads(payload[1]), source)
        self.assertNotIn(b'{{', body)


    def test_saraguro_territory_is_reachable_and_official_capture_stays_disabled(self):
        with patch('app.psycopg.connect') as connect:
            connect.return_value.__enter__.return_value.execute.return_value.fetchone.return_value = (None,)
            request = client('unused-by-this-test')
            status, _, body = request('GET', '/')
            self.assertEqual(status, '200 OK')
            self.assertIn(b'href="/loja">Consultar juntas de Loja</a>', body)
            self.assertIn(b'action="/captures"', body)
            status, headers, body = request('GET', '/loja')
            self.assertEqual((status, headers['Content-Type']), ('200 OK', 'text/html; charset=utf-8'))
            self.assertEqual(request('GET', '/saraguro'), (status, headers, body))
            self.assertIn('16 cantones, 104 parroquias, 200 recintos y 1.312 juntas'.encode(), body)
            self.assertIn(b'<strong>Conteo</strong>', body)
            self.assertIn(b'Territorio de captura:</strong> Saraguro, Loja', body)
            self.assertIn(b'11 parroquias, 18 recintos y 87 juntas', body)
            self.assertIn(b'type="button" disabled>Adjuntar acta', body)
            self.assertIn(b'type="button" disabled>Guardar borrador', body)


class CaptureTest(unittest.TestCase):
    def test_confirmed_json_preserves_canonical_and_disputed_evidence(self):
        request = client(self.fresh_database())
        path = '/pilot/actas-confirmadas'
        key = {'process': 'DEMO-2027', 'mesa': 'DEMO-07', 'dignity': 'mayor'}
        lookup = path + '?process=DEMO-2027&mesa=DEMO-07&dignity=mayor'
        votes = {'options': {'DEMO-A': 94, 'DEMO-B': 58}, 'blanks': 3, 'nulls': 0}
        first = dict(key, confirmed=True, act='DEMO-M07', kind='mesa', votes=votes)

        def assert_response(response, status, payload):
            code, headers, body = response
            self.assertEqual((code, headers['Content-Type'], body),
                             (status, 'application/json; charset=utf-8',
                              json.dumps(payload, separators=(',', ':')).encode()))

        def post(payload):
            return request('POST', path, json.dumps(payload).encode(), 'application/json')

        error = {'status': 'invalid'}
        absent = {'status': 'not_found'}
        invalid_inputs = [dict(first, confirmed=False), dict(first, image='opaque'),
                          dict(first, votes=dict(votes, blanks=None)), dict(first, process='140')]
        for invalid in invalid_inputs:
            assert_response(post(invalid), '400 Bad Request', error)
            assert_response(request('GET', lookup), '404 Not Found', absent)
        for body, content_type in [(b'{"confirmed":true,"confirmed":false}', 'application/json'),
                                   (b'{', 'application/json'), (b' ' * 16385, 'application/json'),
                                   (b'{}', 'multipart/form-data')]:
            assert_response(request('POST', path, body, content_type), '400 Bad Request', error)
            assert_response(request('GET', lookup), '404 Not Found', absent)
        assert_response(post(first), '201 Created', {'status': 'registered'})
        assert_response(post(dict(first, votes=dict(votes, options={'DEMO-B': 58, 'DEMO-A': 94}))),
                        '200 OK', {'status': 'duplicate'})
        second = dict(first, act='DEMO-J04', kind='junta')
        assert_response(post(second), '200 OK', {'status': 'corroborated'})
        assert_response(post(second), '200 OK', {'status': 'duplicate'})
        alternative = dict(votes, blanks=4)
        disputed = dict(second, votes=alternative)
        for _ in range(2):
            assert_response(post(disputed), '409 Conflict', {'status': 'disputed'})
        code, _, body = request('GET', lookup)
        self.assertEqual(code, '200 OK')
        self.assertEqual(json.loads(body), {'key': key, 'canonical':
                          {'act': 'DEMO-M07', 'kind': 'mesa', 'votes': votes},
                          'observations': [
                              {'act': 'DEMO-J04', 'kind': 'junta', 'votes': votes, 'status': 'corroborated'},
                              {'act': 'DEMO-J04', 'kind': 'junta', 'votes': alternative, 'status': 'disputed'}]})
        assert_response(post(dict(first, dignity='council-rural')), '201 Created', {'status': 'registered'})

    def test_pilot_panel_keeps_expected_units_separate_from_intake(self):
        request = client(self.fresh_database())
        overview = '/pilot/panel/datos'
        tally = {'options': {'DEMO-A': 86, 'DEMO-B': 42}, 'blanks': 0, 'nulls': 2}

        def panel():
            status, headers, body = request('GET', overview)
            self.assertEqual((status, headers['Content-Type']), ('200 OK', 'application/json; charset=utf-8'))
            return json.loads(body)

        def submit(mesa, act, votes, kind='mesa'):
            evidence = {'process': 'DEMO-2027', 'mesa': mesa, 'dignity': 'mayor', 'act': act,
                        'kind': kind, 'confirmed': True, 'votes': votes}
            status, _, body = request('POST', '/pilot/actas-confirmadas', json.dumps(evidence).encode(), 'application/json')
            return status, json.loads(body)

        initial = panel()
        self.assertEqual(initial['process'], 'DEMO-2027')
        self.assertEqual(initial['unassigned'], 0)
        self.assertEqual([(unit['mesa'], unit['dignity'], unit['canton'], unit['parish'], unit['status'])
                          for unit in initial['units']], [
            ('DEMO-03', 'mayor', '305', '4145', 'missing'),
            ('DEMO-07', 'mayor', '305', '4145', 'missing'),
            ('DEMO-02', 'mayor', '300', '4235', 'missing'),
            ('DEMO-06', 'parish', '300', '4235', 'missing')])
        self.assertEqual(submit('DEMO-03', 'DEMO-M03', tally), ('201 Created', {'status': 'registered'}))
        self.assertEqual(panel()['units'][0]['status'], 'registered')
        self.assertEqual(submit('DEMO-03', 'DEMO-J03', tally, 'junta'), ('200 OK', {'status': 'corroborated'}))
        corroborated = panel()['units'][0]
        self.assertEqual((corroborated['status'], corroborated['act'], corroborated['votes']),
                         ('corroborated', 'DEMO-M03', tally))
        self.assertEqual(submit('DEMO-03', 'DEMO-J04', dict(tally, blanks=1), 'junta'),
                         ('409 Conflict', {'status': 'disputed'}))
        self.assertEqual(submit('DEMO-99', 'DEMO-M99', tally), ('201 Created', {'status': 'registered'}))
        final = panel()
        self.assertEqual(final['unassigned'], 1)
        self.assertEqual(final['units'][0], {'mesa': 'DEMO-03', 'dignity': 'mayor', 'canton': '305',
                                            'parish': '4145', 'status': 'disputed', 'act': 'DEMO-M03'})
        self.assertEqual(final['units'][1:], initial['units'][1:])
        lookup = '/pilot/actas-confirmadas?process=DEMO-2027&mesa=DEMO-03&dignity=mayor'
        status, _, body = request('GET', lookup)
        self.assertEqual(status, '200 OK')
        self.assertEqual([item['status'] for item in json.loads(body)['observations']], ['corroborated', 'disputed'])
        self.assertEqual(json.loads(body)['canonical']['votes'], tally)

    def test_concurrent_json_confirms_one_canonical_tally(self):
        request = client(self.fresh_database())
        path = '/pilot/actas-confirmadas'
        barrier = Barrier(2, timeout=5)

        def submit(value):
            record = {'process': 'DEMO-2027', 'mesa': 'DEMO-07', 'dignity': 'mayor',
                      'confirmed': True, 'act': f'DEMO-{value}', 'kind': 'mesa',
                      'votes': {'options': {'DEMO-A': value}, 'blanks': 0, 'nulls': 0}}
            barrier.wait()
            return request('POST', path, json.dumps(record).encode(), 'application/json')

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = [(code, json.loads(body)['status']) for code, _, body in pool.map(submit, (1, 2))]
        self.assertCountEqual(results, [('201 Created', 'registered'), ('409 Conflict', 'disputed')])
        code, _, body = request('GET', path + '?process=DEMO-2027&mesa=DEMO-07&dignity=mayor')
        self.assertEqual(code, '200 OK')
        ledger = json.loads(body)
        self.assertEqual(len(ledger['observations']), 1)
        values = [ledger['canonical']['votes']['options']['DEMO-A'],
                  ledger['observations'][0]['votes']['options']['DEMO-A']]
        self.assertCountEqual(values, [1, 2])

    def fresh_database(self):
        dsn = os.environ.get('TEST_DATABASE_URL')
        if not dsn:
            self.fail('TEST_DATABASE_URL must point to a disposable PostgreSQL database')
        schema_name = 'conteo_test_' + uuid4().hex
        schema = sql.Identifier(schema_name)
        with psycopg.connect(dsn) as db:
            db.execute(sql.SQL('CREATE SCHEMA {}').format(schema))

        def cleanup():
            with psycopg.connect(dsn) as db:
                db.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(schema))
        self.addCleanup(cleanup)
        return make_conninfo(dsn, options='-c search_path=' + schema_name)

    def test_cantonal_database_binding_rejects_other_profiles_and_legacy_reuse(self):
        database = self.fresh_database()
        create_app(database, 'saraguro')
        create_app(database, 'saraguro')
        for profile in ('macara', None):
            with self.subTest(profile=profile), self.assertRaisesRegex(ValueError, 'different Conteo installation'):
                create_app(database, profile)
        legacy = self.fresh_database()
        create_app(legacy)
        with self.assertRaisesRegex(ValueError, 'requires a new PostgreSQL database'):
            create_app(legacy, 'saraguro')

    def test_capture_survives_restart_and_preserves_original(self):
        database = self.fresh_database()
        request = client(database)
        status, headers, content = upload(request, 'DEMO-01')
        self.assertEqual((status, content), ('303 See Other', b''))
        location = headers['Location']
        status, _, content = request('GET', location)
        self.assertEqual(status, '200 OK')
        self.assertIn(b'DEMO-01', content)
        request = client(database)
        status, headers, content = request('GET', location + '/original')
        self.assertEqual((status, headers['Content-Type'], content), ('200 OK', 'image/png', PNG))

    def test_approval_and_replacement_match_csv_and_preserve_history(self):
        database = self.fresh_database()
        request = client(database)
        def capture(board):
            image = (Path(__file__).parent / 'fixtures' / f'{board}.png').read_bytes()
            status, headers, body = upload(request, board, image)
            self.assertEqual((status, body), ('303 See Other', b''))
            location = headers['Location']
            status, headers, body = request('GET', location + '/original')
            self.assertEqual((status, headers['Content-Type'], body), ('200 OK', 'image/png', image))
            return location

        def draft(location, votes):
            status, headers, body = request('POST', location + '/revisions', votes,
                                            'application/x-www-form-urlencoded')
            self.assertEqual((status, body), ('303 See Other', b''))
            revision = headers['Location']
            status, _, body = request('GET', revision)
            self.assertEqual(status, '200 OK')
            self.assertIn((location + '/original').encode(), body)
            return revision

        def approve(revision):
            status, headers, body = request('POST', revision + '/approve')
            self.assertEqual((status, headers.get('Location'), body), ('303 See Other', '/results', b''))

        def results(a, b, valid, blank, null, total, coverage):
            status, headers, body = request('GET', '/results.csv')
            expected = ('candidate_a,candidate_b,valid,blank,null,total,counted_boards,expected_boards\r\n'
                        f'{a},{b},{valid},{blank},{null},{total},{coverage},3\r\n').encode()
            self.assertEqual((status, headers['Content-Type'], body), ('200 OK', 'text/csv; charset=utf-8', expected))
            status, _, body = request('GET', '/results')
            self.assertEqual(status, '200 OK')
            self.assertIn(f'{coverage} de 3 juntas'.encode(), body)
            for label, value in (('Candidatura A', a), ('Candidatura B', b), ('Total', total)):
                self.assertIn(f'<dt>{label}</dt><dd>{value}</dd>'.encode(), body)

        first, second = capture('DEMO-01'), capture('DEMO-02')
        approve(draft(first, b'a=60&b=30&blank=5&null=5'))
        old = draft(second, b'a=35&b=45&blank=4&null=6')
        results(60, 30, 90, 5, 5, 100, 1)
        approve(old)
        results(95, 75, 170, 9, 11, 190, 2)
        stale = draft(second, b'a=42&b=38&blank=4&null=6')
        replacement = draft(second, b'a=40&b=40&blank=4&null=6')
        results(95, 75, 170, 9, 11, 190, 2)
        approve(replacement)
        for revision in (old, stale, replacement):
            status, headers, body = request('POST', revision + '/approve')
            self.assertEqual((status, headers.get('Location'), body), (
                '409 Conflict', None, b'Revision already approved or based on an older result'))
            results(100, 70, 170, 9, 11, 190, 2)
        status, _, body = request('GET', old)
        self.assertEqual(status, '200 OK')
        self.assertIn(b'Sustituida', body)
