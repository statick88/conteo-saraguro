"""Loopback-only tally demonstration; never use with real election data."""

import argparse
import csv
import io
import json
from email import policy
from email.parser import BytesParser
import os
import re
import sys

import psycopg
from psycopg.types.json import Jsonb
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from catalog_page import load_installation, render_loja_page

BOARDS = ('DEMO-01', 'DEMO-02', 'DEMO-03')
MAX_IMAGE_BYTES = 4 * 1024 * 1024
PNG_SIGNATURE = b'\x89PNG\r\n\x1a\n'


def respond(start, status, data=b'', content_type='text/plain; charset=utf-8', headers=()):
    start(status, [('Content-Type', content_type), ('Content-Length', str(len(data))),
                   ('X-Content-Type-Options', 'nosniff'), ('Cache-Control', 'no-store'), *headers])
    return [data]


def page(start, title, content):
    return respond(start, '200 OK', (
        '<!doctype html><html lang="es"><meta charset="utf-8">'
        f'<title>{title}</title><body><p>Datos sintéticos · Resultados no oficiales</p>'
        f'<main><h1>{title}</h1>{content}</main></body></html>'
    ).encode(), 'text/html; charset=utf-8')


def capture_input(env):
    size = int(env.get('CONTENT_LENGTH') or '0')
    kind = env.get('CONTENT_TYPE', '')
    if not 0 < size <= MAX_IMAGE_BYTES + 4096:
        raise ValueError('Invalid upload size')
    if '\r' in kind or '\n' in kind or len(kind) > 256:
        raise ValueError('Invalid content type')
    data = env['wsgi.input'].read(size)
    message = BytesParser(policy=policy.default).parsebytes(
        b'Content-Type: ' + kind.encode('ascii') + b'\r\n\r\n' + data)
    if len(data) != size or message.get_content_type() != 'multipart/form-data' or message.defects:
        raise ValueError('Expected multipart upload')
    fields = {}
    for part in message.iter_parts():
        name = part.get_param('name', header='content-disposition')
        if name not in {'board', 'image'} or name in fields or part.is_multipart():
            raise ValueError('Invalid form fields')
        fields[name] = part.get_payload(decode=True)
    board = (fields.get('board') or b'').decode('ascii')
    image = fields.get('image') or b''
    if board not in BOARDS or len(image) > MAX_IMAGE_BYTES or not image.startswith(PNG_SIGNATURE):
        raise ValueError('Select a demonstration board and a PNG up to 4 MiB')
    return board, image


VOTE_FIELDS = (('a', 'Candidatura A'), ('b', 'Candidatura B'),
               ('blank', 'Blancos'), ('null', 'Nulos'))
RESULT_KEYS = ('candidate_a', 'candidate_b', 'valid', 'blank', 'null', 'total',
               'counted_boards', 'expected_boards')


def vote_input(env):
    size = int(env.get('CONTENT_LENGTH') or '0')
    if env.get('CONTENT_TYPE') != 'application/x-www-form-urlencoded' or not 0 < size <= 256:
        raise ValueError('Invalid vote form')
    fields = parse_qs(env['wsgi.input'].read(size).decode('ascii'), strict_parsing=True)
    if fields.keys() != {name for name, _ in VOTE_FIELDS}:
        raise ValueError('Missing or unexpected vote fields')
    values = []
    for name, _ in VOTE_FIELDS:
        value = fields[name]
        if len(value) != 1 or not re.fullmatch(r'[0-9]{1,6}', value[0]):
            raise ValueError('Expected non-negative whole votes')
        values.append(int(value[0]))
    return values


def results_page(db, start, export):
    a, b, blank, null, count = db.execute('''
        SELECT COALESCE(SUM(r.a),0), COALESCE(SUM(r.b),0),
               COALESCE(SUM(r.blank),0), COALESCE(SUM(r.nulls),0), COUNT(*)
        FROM active JOIN revisions r ON r.id = active.revision_id
    ''').fetchone()
    valid = a + b
    total = valid + blank + null
    if export:
        buffer = io.StringIO()
        rows = csv.writer(buffer)
        rows.writerow(RESULT_KEYS)
        rows.writerow((a, b, valid, blank, null, total, count, len(BOARDS)))
        return respond(start, '200 OK', buffer.getvalue().encode(), 'text/csv; charset=utf-8',
                       [('Content-Disposition', 'attachment; filename="results.csv"')])
    labels = ('Candidatura A', 'Candidatura B', 'Válidos', 'Blancos', 'Nulos', 'Total')
    results = ''.join(f'<dt>{label}</dt><dd>{value}</dd>' for label, value in
                      zip(labels, (a, b, valid, blank, null, total)))
    title = 'Resultados · dignidad sintética única'
    return respond(start, '200 OK', (
        '<!doctype html><html lang="es-EC"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>{title}</title><style>'
        '*{box-sizing:border-box}body{margin:0;background:#f2f5f8;color:#14243b;font:1rem/1.55 system-ui,sans-serif}'
        'header{background:#14243b;color:white;padding:1rem max(1rem,calc((100% - 48rem)/2))}'
        'main{max-width:48rem;margin:auto;padding:1.25rem}'
        'h1{font-size:clamp(1.75rem,4vw,2.75rem);line-height:1.15;margin:0 0 .75rem}'
        'dl{display:grid;grid-template-columns:minmax(0,1fr) auto;background:white;'
        'border:1px solid #becbd9;border-radius:.75rem;padding:.25rem 1rem}'
        'dt,dd{margin:0;padding:.625rem 0;border-bottom:1px solid #d6e0eb}'
        'dd{text-align:end;font-weight:700;font-variant-numeric:tabular-nums;padding-inline-start:1rem}'
        'dt:last-of-type,dd:last-of-type{border-bottom:0;font-weight:700}'
        'nav{display:flex;flex-wrap:wrap;gap:.75rem}nav a{display:inline-flex;align-items:center;'
        'min-height:44px;padding:.45rem .8rem;border:1px solid #5b6b80;border-radius:.4rem;color:#194d85}'
        'a:focus-visible{outline:3px solid #165aaa;outline-offset:3px}'
        '</style></head><body><header>Datos sintéticos · Resultados no oficiales</header>'
        f'<main><h1>{title}</h1><p>{count} de {len(BOARDS)} juntas</p><dl>{results}</dl>'
        '<nav aria-label="Enlaces de resultados"><a href="/results.csv">Descargar CSV</a>'
        '<a href="/">Actas</a></nav></main></body></html>'
    ).encode(), 'text/html; charset=utf-8')


def revision_route(db, env, start, match):
    rid = int(match[1])
    if match[2]:
        if env['REQUEST_METHOD'] != 'POST':
            return respond(start, '405 Method Not Allowed', headers=[('Allow', 'POST')])
        # Serialize approvals before reading the active revision. Under READ COMMITTED,
        # the next statement sees any approval committed by the preceding transaction.
        db.execute('SELECT pg_advisory_xact_lock(1129270868, 1)')
    row = db.execute('''
        SELECT r.capture_id, c.board, r.a, r.b, r.blank, r.nulls, r.predecessor,
               r.approved, active.revision_id
        FROM revisions r JOIN captures c ON c.id = r.capture_id
        LEFT JOIN active ON active.board = c.board WHERE r.id = %s
    ''', (rid,)).fetchone()
    if not row:
        return respond(start, '404 Not Found', b'Not found')
    cid, board, a, b, blank, null, predecessor, approved, current = row
    if match[2]:
        if approved or current != predecessor:
            return respond(start, '409 Conflict', b'Revision already approved or based on an older result')
        db.execute('UPDATE revisions SET approved = 1 WHERE id = %s', (rid,))
        db.execute('INSERT INTO active VALUES (%s, %s) ON CONFLICT(board) DO UPDATE SET revision_id=excluded.revision_id', (board, rid))
        return respond(start, '303 See Other', headers=[('Location', '/results')])
    if env['REQUEST_METHOD'] != 'GET':
        return respond(start, '405 Method Not Allowed', headers=[('Allow', 'GET')])
    state = ('Aprobada' if current == rid else 'Sustituida') if approved else 'Pendiente de aprobación'
    values = ''.join(f'<li>{label}: {value}</li>' for (_, label), value in zip(VOTE_FIELDS, (a, b, blank, null)))
    action = '' if approved else f'<form method="post" action="/revisions/{rid}/approve"><button>Aprobar revisión</button></form>'
    return page(start, f'Revisión {rid} · {board}', f'<p>{state}</p><ul>{values}</ul>{action}'
                f'<img src="/captures/{cid}/original" alt="Acta original" style="max-width:100%">'
                f'<p><a href="/captures/{cid}">Volver al acta</a></p>')


PILOT_ACT_PATH = '/pilot/actas-confirmadas'
PILOT_KEY = ('process', 'mesa', 'dignity')
PILOT_DIGNITIES = ('province', 'mayor', 'council', 'council-rural', 'parish')
CANTONAL_DIGNITIES = tuple(dignity for dignity in PILOT_DIGNITIES if dignity != 'province')
PANEL_PROCESS = 'DEMO-2027'
# Rehearsal-only reference locations. These are not assignments to real polling boards.
CANTONAL_DEMO_PARISH = {'saraguro': '4145'}
# Explicit rehearsal units. Geographic labels do not imply official ballot assignments.
PANEL_EXPECTED = (
    ('DEMO-03', 'mayor', '305', '4145'),
    ('DEMO-07', 'mayor', '305', '4145'),
    ('DEMO-02', 'mayor', '300', '4235'),
    ('DEMO-06', 'parish', '300', '4235'),
)


def unique_json_fields(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError('Duplicate JSON keys')
    return data


def demo_id(value):
    return isinstance(value, str) and re.fullmatch(r'DEMO-[A-Z0-9-]{1,24}', value) is not None


def pilot_key(data, allowed_units=None):
    if not demo_id(data['process']) or not demo_id(data['mesa']) or data['dignity'] not in PILOT_DIGNITIES:
        raise ValueError('Invalid synthetic key')
    key = tuple(data[field] for field in PILOT_KEY)
    if allowed_units is not None and (key[0] != PANEL_PROCESS or key[1:] not in allowed_units):
        raise ValueError('Synthetic rehearsal unit is outside this installation')
    return key


def pilot_input(env, allowed_units=None):
    size = env.get('CONTENT_LENGTH', '')
    if env.get('CONTENT_TYPE') != 'application/json' or not re.fullmatch(r'[0-9]{1,5}', size):
        raise ValueError('Invalid JSON body')
    length = int(size)
    if not 0 < length <= 16384:
        raise ValueError('Invalid JSON size')
    body = env['wsgi.input'].read(length)
    if len(body) != length:
        raise ValueError('Incomplete JSON body')
    data = json.loads(body.decode('utf-8'), object_pairs_hook=unique_json_fields)
    if not isinstance(data, dict) or data.keys() != {*PILOT_KEY, 'confirmed', 'act', 'kind', 'votes'}:
        raise ValueError('Invalid JSON fields')
    key = pilot_key(data, allowed_units)
    if data['confirmed'] is not True or not demo_id(data['act']) or data['kind'] not in ('mesa', 'junta'):
        raise ValueError('Invalid act confirmation')
    votes = data['votes']
    if not isinstance(votes, dict) or votes.keys() != {'options', 'blanks', 'nulls'}:
        raise ValueError('Invalid tally fields')
    options = votes['options']
    if not isinstance(options, dict) or not 1 <= len(options) <= 64 or not all(map(demo_id, options)):
        raise ValueError('Invalid synthetic options')
    if any(type(value) is not int or not 0 <= value <= 9999
           for value in (*options.values(), votes['blanks'], votes['nulls'])):
        raise ValueError('Invalid vote value')
    return key, {field: data[field] for field in ('act', 'kind', 'votes')}


def record_pilot_act(db, key, evidence):
    inserted = db.execute('''INSERT INTO pilot_actas (process, mesa, dignity, canonical)
        VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING RETURNING 1''', (*key, Jsonb(evidence))).fetchone()
    if inserted:
        return '201 Created', 'registered'
    # Serialize evidence updates for this mesa and dignity without locking unrelated tallies.
    canonical, observations = db.execute('''SELECT canonical, observations FROM pilot_actas
        WHERE (process, mesa, dignity) = (%s, %s, %s) FOR UPDATE''', key).fetchone()
    same_votes = canonical['votes'] == evidence['votes']
    status = 'corroborated' if same_votes else 'disputed'
    observation = dict(evidence, status=status)
    repeated = evidence == canonical or observation in observations
    if not repeated:
        db.execute('''UPDATE pilot_actas SET observations = observations || %s
            WHERE (process, mesa, dignity) = (%s, %s, %s)''', (Jsonb([observation]), *key))
    if not same_votes:
        return '409 Conflict', 'disputed'
    return '200 OK', 'duplicate' if repeated else status


def pilot_act_route(database, method, env, start, allowed_units=None):
    def reply(status, data):
        return respond(start, status, json.dumps(data, separators=(',', ':')).encode(),
                       'application/json; charset=utf-8')

    try:
        if method == 'POST':
            key, evidence = pilot_input(env, allowed_units)
        else:
            query = parse_qs(env.get('QUERY_STRING', ''), strict_parsing=True, max_num_fields=3)
            if query.keys() != set(PILOT_KEY) or any(len(values) != 1 for values in query.values()):
                raise ValueError('Invalid lookup key')
            key = pilot_key({field: values[0] for field, values in query.items()}, allowed_units)
    except (ValueError, RecursionError):
        return reply('400 Bad Request', {'status': 'invalid'})
    with psycopg.connect(database) as db:
        if method == 'POST':
            status, result = record_pilot_act(db, key, evidence)
        else:
            row = db.execute('''SELECT canonical, observations FROM pilot_actas
                WHERE (process, mesa, dignity) = (%s, %s, %s)''', key).fetchone()
    if method == 'POST':
        return reply(status, {'status': result})
    if row is None:
        return reply('404 Not Found', {'status': 'not_found'})
    return reply('200 OK', {'key': dict(zip(PILOT_KEY, key)), 'canonical': row[0], 'observations': row[1]})


def pilot_panel_data(database, start, expected=PANEL_EXPECTED):
    mesas, dignities, _, _ = zip(*expected)
    with psycopg.connect(database) as db:
        # Counts and states share one PostgreSQL snapshot. History stays in the keyed lookup.
        rows = db.execute('''WITH expected AS (
                SELECT * FROM unnest(%s::text[], %s::text[]) WITH ORDINALITY AS e(mesa, dignity, position)
            ), unmatched AS (
                SELECT count(*) AS count FROM pilot_actas a WHERE a.process = %s
                AND NOT EXISTS (SELECT FROM expected e WHERE (e.mesa, e.dignity) = (a.mesa, a.dignity))
            ), statuses AS (
                SELECT e.position, a.canonical, CASE
                    WHEN a.canonical IS NULL THEN 'missing'
                    WHEN a.observations @> '[{"status":"disputed"}]'::jsonb THEN 'disputed'
                    WHEN a.observations @> '[{"status":"corroborated"}]'::jsonb THEN 'corroborated'
                    ELSE 'registered' END AS status
                FROM expected e LEFT JOIN pilot_actas a ON a.process = %s
                    AND (a.mesa, a.dignity) = (e.mesa, e.dignity)
            ) SELECT status, canonical->>'act',
                CASE WHEN status = 'corroborated' THEN canonical->'votes' END, unmatched.count
                FROM statuses CROSS JOIN unmatched ORDER BY position''',
            (list(mesas), list(dignities), PANEL_PROCESS, PANEL_PROCESS)).fetchall()
    units = []
    for (mesa, dignity, canton, parish), (status, act, votes, _) in zip(expected, rows, strict=True):
        unit = dict(mesa=mesa, dignity=dignity, canton=canton, parish=parish, status=status)
        if act is not None:
            unit['act'] = act
        if votes is not None:
            unit['votes'] = votes
        units.append(unit)
    body = json.dumps({'process': PANEL_PROCESS, 'unassigned': rows[0][3], 'units': units},
                      separators=(',', ':')).encode()
    return respond(start, '200 OK', body, 'application/json; charset=utf-8')


def render_pilot_panel(territory=None, installation=None):
    root = Path(__file__).resolve().parent
    if territory is None:
        territory = json.loads((root / 'catalogs' / 'loja-territory.json').read_bytes())
    filters = [(canton['id'], canton['name'], [(parish['id'], parish['name'])
                for parish in canton['parishes']]) for canton in territory['cantons']]
    payload = json.dumps(filters, separators=(',', ':')).replace('<', '\\u003c').encode()
    html = (root / 'pilot-panel.html').read_bytes().replace(b'__PANEL_TERRITORY__', payload)
    if installation is not None:
        html = html.replace(b'Ver toda la provincia', 'Ver todo el cantón'.encode())
        html = html.replace(b"'Nivel provincial','Loja'", ("'Nivel cantonal'," + json.dumps(installation['label'])).encode())
    return localize_pilot(html, installation)


def localize_pilot(html, installation):
    if installation is None:
        return html
    return (html.replace('CONTEO · LOJA'.encode(), f'CONTEO · {installation["label"].upper()}'.encode())
            .replace('<option value="province">Prefectura y viceprefectura</option>'.encode(), b''))


def bind_installation_database(db, profile):
    # Serialize startup binding, including the legacy (unscoped) application.
    db.execute('SELECT pg_advisory_xact_lock(746086504)')
    exists = db.execute("SELECT to_regclass('conteo_installation')").fetchone()[0]
    if exists:
        bound = db.execute('SELECT profile FROM conteo_installation WHERE singleton').fetchone()
        if bound != (profile,):
            raise ValueError('PostgreSQL belongs to a different Conteo installation')
    elif profile is not None:
        legacy = db.execute("SELECT to_regclass('captures'), to_regclass('pilot_actas')").fetchone()
        if any(item is not None for item in legacy):
            raise ValueError('A canton profile requires a new PostgreSQL database')
        db.execute('''CREATE TABLE conteo_installation (
            singleton BOOLEAN PRIMARY KEY CHECK (singleton), profile TEXT NOT NULL
        )''')
        db.execute('INSERT INTO conteo_installation VALUES (TRUE, %s)', (profile,))



def create_app(database, profile=None):
    directory_page = render_loja_page(profile)
    territory, installation = load_installation(profile) if profile is not None else (None, None)
    expected, allowed_units = PANEL_EXPECTED, None
    if installation is not None:
        parish = CANTONAL_DEMO_PARISH[profile]
        if parish not in {item['id'] for item in territory['cantons'][0]['parishes']}:
            raise ValueError('Synthetic reference parish does not match profile')
        expected = tuple(('DEMO-01', dignity, installation['canton'], parish) for dignity in CANTONAL_DIGNITIES)
        allowed_units = frozenset((mesa, dignity) for mesa, dignity, _, _ in expected)
    catalog_paths = ('/loja', '/saraguro') if installation is None else ('/catalogo', '/' + profile)
    catalog_link = ('<a href="/loja">Consultar juntas de Loja</a>' if installation is None else
                    '<a href="/catalogo">Consultar juntas del cantón</a>')
    with psycopg.connect(database) as db:
        bind_installation_database(db, profile)
        db.execute('''CREATE TABLE IF NOT EXISTS captures (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, board TEXT NOT NULL, image BYTEA NOT NULL
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS revisions (
            id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, capture_id BIGINT NOT NULL REFERENCES captures(id),
            a INTEGER NOT NULL, b INTEGER NOT NULL, blank INTEGER NOT NULL, nulls INTEGER NOT NULL,
            predecessor BIGINT REFERENCES revisions(id), approved INTEGER NOT NULL DEFAULT 0
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS active (
            board TEXT PRIMARY KEY, revision_id BIGINT NOT NULL REFERENCES revisions(id)
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS pilot_actas (
            process TEXT NOT NULL, mesa TEXT NOT NULL, dignity TEXT NOT NULL,
            canonical JSONB NOT NULL CHECK (jsonb_typeof(canonical) = 'object'),
            observations JSONB NOT NULL DEFAULT '[]' CHECK (jsonb_typeof(observations) = 'array'),
            PRIMARY KEY (process, mesa, dignity)
        )''')

    def app(env, start):
        method, path = env['REQUEST_METHOD'], env['PATH_INFO']
        if method == 'GET' and path == '/pilot/panel':
            return respond(start, '200 OK', render_pilot_panel(territory, installation), 'text/html; charset=utf-8')
        if method == 'GET' and path == '/pilot/panel/datos':
            return pilot_panel_data(database, start, expected)
        if method == 'GET' and path == '/pilot/registro':
            registration = Path(__file__).with_name('pilot-registration.html').read_bytes()
            return respond(start, '200 OK', localize_pilot(registration, installation), 'text/html; charset=utf-8')
        if path == PILOT_ACT_PATH and method in ('GET', 'POST'):
            return pilot_act_route(database, method, env, start, allowed_units)
        if method == 'GET' and path in catalog_paths:
            return respond(start, '200 OK', directory_page, 'text/html; charset=utf-8')
        if method == 'GET' and path in ('/results', '/resultados', '/results.csv'):
            with psycopg.connect(database) as db:
                return results_page(db, start, path.endswith('.csv'))
        revision = re.fullmatch(r'/revisions/([1-9][0-9]{0,17})(/approve)?', path)
        if revision:
            with psycopg.connect(database) as db:
                return revision_route(db, env, start, revision)
        draft = re.fullmatch(r'/captures/([1-9][0-9]{0,17})/revisions', path)
        if method == 'POST' and draft:
            try:
                votes = vote_input(env)
            except ValueError:
                return respond(start, '400 Bad Request', b'Invalid vote form')
            cid = int(draft[1])
            with psycopg.connect(database) as db:
                row = db.execute('SELECT active.revision_id FROM captures c LEFT JOIN active ON active.board=c.board WHERE c.id=%s', (cid,)).fetchone()
                if not row:
                    return respond(start, '404 Not Found', b'Not found')
                rid = db.execute('INSERT INTO revisions(capture_id,a,b,blank,nulls,predecessor) VALUES (%s,%s,%s,%s,%s,%s) RETURNING id',
                                 (cid, *votes, row[0])).fetchone()[0]
            return respond(start, '303 See Other', headers=[('Location', f'/revisions/{rid}')])
        if method == 'GET' and path == '/':
            with psycopg.connect(database) as db:
                rows = db.execute('SELECT id, board FROM captures ORDER BY id').fetchall()
            options = ''.join(f'<option>{board}</option>' for board in BOARDS)
            links = ''.join(f'<li><a href="/captures/{cid}">{board} · {cid}</a></li>' for cid, board in rows)
            return respond(start, '200 OK', (
                '<!doctype html><html lang="es-EC"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width,initial-scale=1">'
                '<title>Conteo de actas</title><style>'
                '*{box-sizing:border-box}body{margin:0;background:#f2f5f8;color:#14243b;font:1rem/1.55 system-ui,sans-serif}'
                'header{background:#14243b;color:white;padding:1rem max(1rem,calc((100% - 48rem)/2))}'
                'main{max-width:48rem;margin:auto;padding:1.25rem}'
                'h1{font-size:clamp(1.75rem,4vw,2.75rem);line-height:1.15;margin:0 0 .75rem}'
                'h2{font-size:1.25rem;margin:0 0 .75rem}'
                'nav{display:flex;flex-wrap:wrap;gap:.4rem 1rem;margin-bottom:1.25rem}'
                'section{background:white;border:1px solid #becbd9;border-radius:.75rem;padding:1rem;margin:1rem 0}'
                'form{display:grid;gap:.85rem}label{display:grid;gap:.25rem;font-weight:650;min-width:0}'
                'input,select,button{font:inherit;min-height:44px;border:1px solid #5b6b80;border-radius:.4rem;padding:.45rem .65rem}'
                'input,select{width:100%;background:white;color:inherit}'
                'button{justify-self:start;background:#14243b;color:white;font-weight:700;cursor:pointer}'
                'a{color:#194d85}:focus-visible{outline:3px solid #165aaa;outline-offset:3px}'
                '</style></head><body><header>Datos sintéticos · Resultados no oficiales</header>'
                '<main><h1>Conteo de actas</h1><nav aria-label="Herramientas del piloto">'
                f'{catalog_link}'
                '<a href="/pilot/registro">Registrar acta de prueba en JSON</a>'
                '<a href="/pilot/panel">Panel de actas de prueba</a></nav>'
                '<section aria-labelledby="capture-title"><h2 id="capture-title">Captura de demostración</h2>'
                '<form method="post" action="/captures" enctype="multipart/form-data">'
                f'<label>Junta <select name="board">{options}</select></label>'
                '<label>Imagen PNG <input type="file" name="image" accept="image/png" required></label>'
                '<button>Guardar acta</button></form></section>'
                '<section aria-labelledby="saved-title"><h2 id="saved-title">Actas guardadas</h2>'
                f'<ul>{links}</ul><p><a href="/results">Ver resultados</a></p></section></main></body></html>'
            ).encode(), 'text/html; charset=utf-8')
        if method == 'POST' and path == '/captures':
            try:
                board, image = capture_input(env)
            except ValueError:
                return respond(start, '400 Bad Request', b'Invalid capture')
            with psycopg.connect(database) as db:
                cid = db.execute('INSERT INTO captures(board, image) VALUES (%s, %s) RETURNING id', (board, image)).fetchone()[0]
            return respond(start, '303 See Other', headers=[('Location', f'/captures/{cid}')])
        match = re.fullmatch(r'/captures/([1-9][0-9]{0,17})(/original)?', path)
        if method == 'GET' and match:
            cid = int(match[1])
            with psycopg.connect(database) as db:
                row = db.execute('SELECT board, image FROM captures WHERE id = %s', (cid,)).fetchone()
                revisions = db.execute('SELECT id FROM revisions WHERE capture_id=%s ORDER BY id DESC', (cid,)).fetchall() if row and not match[2] else []
            if row:
                board, image = row
                if match[2]:
                    return respond(start, '200 OK', image, 'image/png')
                fields = ''.join(f'<label>{label} <input type="number" name="{name}" min="0" max="999999" required></label> '
                                 for name, label in VOTE_FIELDS)
                history = ''.join(f'<li><a href="/revisions/{rid}">Revisión {rid}</a></li>' for (rid,) in revisions)
                return page(start, f'Acta {board}', (
                    f'<img src="/captures/{cid}/original" alt="Imagen original del acta" style="max-width:100%">'
                    f'<form method="post" action="/captures/{cid}/revisions">{fields}'
                    '<button>Guardar revisión</button></form>'
                    f'<h2>Historial</h2><ul>{history}</ul><p><a href="/">Volver a las actas</a></p>'))
        return respond(start, '404 Not Found', b'Not found')

    return app


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Run the local synthetic tally demo.')
    parser.add_argument('--host', default='127.0.0.1', help='Listen address (Compose uses 0.0.0.0 inside its container)')
    parser.add_argument('--port', type=int, default=8765, help='Loopback port')
    args = parser.parse_args()
    database = os.environ.get('DATABASE_URL', '')
    if not database.startswith(('postgresql://', 'postgres://')):
        print('DATABASE_URL must point to PostgreSQL', file=sys.stderr)
        sys.exit(2)
    profile = os.environ.get('CONTEO_CANTON') or None
    try:
        application = create_app(database, profile)
    except ValueError as exc:
        parser.error(str(exc))
    with make_server(args.host, args.port, application) as server:
        print(f'http://127.0.0.1:{server.server_port}', flush=True)
        server.serve_forever()
