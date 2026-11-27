"""Render the Loja directory as a self-contained page from versioned data."""

from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / 'design' / 'saraguro-actas' / '01-captura.html'
CATALOGS = {
    'territory-data': 'loja-territory.json',
    'installation-data': None,
    'list-data': 'loja-candidacies.json',
    'canton-media-data': None,
    'prefecture-media-data': 'prefecture-media/manifest.json',
    'loja-canton-data': 'loja-canton-300.json',
    'olmedo-canton-data': 'loja-canton-311.json',
    'quilanga-canton-data': 'loja-canton-740.json',
    'sozoranga-canton-data': 'loja-canton-345.json',
    'pindal-canton-data': 'loja-canton-730.json',
    'celica-canton-data': 'loja-canton-315.json',
    'chaguarpamba-canton-data': 'loja-canton-815.json',
    'gonzanama-canton-data': 'loja-canton-335.json',
    'macara-canton-data': 'loja-canton-325.json',
    'catamayo-canton-data': 'loja-canton-290.json',
    'zapotillo-canton-data': 'loja-canton-295.json',
    'puyango-canton-data': 'loja-canton-330.json',
    'espindola-canton-data': 'loja-canton-340.json',
    'calvas-canton-data': 'loja-canton-320.json',
    'paltas-canton-data': 'loja-canton-310.json',
}
TOKEN = re.compile(r'\{\{(' + '|'.join(map(re.escape, CATALOGS)) + r')\}\}')


CANTON_PROFILES = {
    'saraguro': ('305', 'Saraguro', 'saraguro-territory.json', 'saraguro-candidacies.json', 'Loja'),
}


def load_installation(profile):
    if profile not in CANTON_PROFILES:
        raise ValueError('Unsupported canton profile')
    canton_id, label, territory_file, roster_file, province = CANTON_PROFILES[profile]
    catalogs = ROOT / 'catalogs'
    territory = json.loads((catalogs / territory_file).read_bytes())
    selected = [canton for canton in territory['cantons'] if canton['id'] == canton_id]
    if len(selected) != 1:
        raise ValueError('Canton territory does not match profile')
    roster_data = json.loads((catalogs / roster_file).read_bytes())
    # The original Saraguro roster stores the provincial slate under `province`.
    if 'canton' in roster_data and (roster_data['canton'], roster_data['province']) != (canton_id, territory['province']):
        raise ValueError('Canton roster does not match profile')
    roster = {key: roster_data[key] for key in ('mayor', 'council', 'council-rural', 'parish', 'checkedOn')
              if key in roster_data}
    return dict(territory, cantons=selected), dict(canton=canton_id, label=label, province=province, roster=roster)


def prefecture_portraits(directory, manifest):
    result = {}
    for record in manifest['records']:
        record_id = record['id']
        if not re.fullmatch(r'[0-9]{1,10}', record_id) or record_id in result:
            raise ValueError('Invalid prefecture portrait profile')
        portraits = result[record_id] = {}
        for photo in record['portraits']:
            slot = photo['slot']
            filename = f'{record_id}-{slot}.jpg'
            if slot not in (1, 2) or slot in portraits or photo['file'] != filename:
                raise ValueError('Invalid prefecture portrait path')
            raw = (directory / filename).read_bytes()
            if (not raw.startswith(b'\xff\xd8\xff') or len(raw) > 25_000
                    or sha256(raw).hexdigest() != photo['sha256']):
                raise ValueError('Invalid prefecture portrait bytes')
            portraits[slot] = {'name': photo['name'], 'src': 'data:image/jpeg;base64,' + b64encode(raw).decode('ascii')}
    return result


def member_portraits(directory, manifest, *, by_parish=False, by_district=False):
    scopes = {}
    for record in manifest['records']:
        record_id, scope = record['id'], record['scope']
        group = record['parish'] if by_parish else scope
        if by_parish:
            if scope != 'parish' or not re.fullmatch(r'[0-9]{1,10}', group):
                raise ValueError('Invalid parish portrait scope')
        elif scope not in ('council', 'council-rural'):
            raise ValueError('Invalid council portrait scope')
        if by_district:
            district = record['district']
            if scope == 'council' and district in ('1', '2'):
                group = f'{scope}-{district}'
            elif scope != 'council-rural' or district is not None:
                raise ValueError('Invalid council portrait district')
        entries = scopes.setdefault(group, {})
        if not re.fullmatch(r'[0-9]{1,10}', record_id) or record_id in entries:
            raise ValueError('Invalid council portrait profile')
        portraits = entries[record_id] = {}
        for photo in record['portraits']:
            rank, role = photo['rank'], photo['role']
            if type(rank) is not int or not 1 <= rank <= 99 or role not in ('principal', 'suplente'):
                raise ValueError('Invalid council portrait slot')
            key, filename = f'{rank}-{role}', f'{record_id}-{rank}-{role}.jpg'
            if key in portraits or photo['file'] != filename:
                raise ValueError('Invalid council portrait path')
            raw = (directory / filename).read_bytes()
            if (not raw.startswith(b'\xff\xd8\xff') or len(raw) > 25_000
                    or sha256(raw).hexdigest() != photo['sha256']):
                raise ValueError('Invalid council portrait bytes')
            portraits[key] = {'name': photo['name'], 'src': 'data:image/jpeg;base64,' + b64encode(raw).decode('ascii')}
    return scopes


def canton_portraits(catalogs, profile=None):
    result = {}
    # Saraguro's roster is part of the original provincial list catalog.
    cantons = {'saraguro': '305'}
    cantons.update({
        token.removesuffix('-canton-data'): Path(filename).stem.removeprefix('loja-canton-')
        for token, filename in CATALOGS.items() if token.endswith('-canton-data')
    })
    if profile is not None:
        cantons = {profile: CANTON_PROFILES[profile][0]}
    for slug, canton in cantons.items():
        contests = result[canton] = {}
        if slug == 'nangaritza':
            # No verified local portraits are bundled for this pilot yet.
            continue
        for contest in ('mayor', 'council', 'parish'):
            directory = catalogs / f'{slug}-{contest}-media'
            manifest = json.loads((directory / 'manifest.json').read_text(encoding='utf-8'))
            if manifest['canton'] != canton:
                raise ValueError(f'Unexpected canton in {directory.name}')
            if contest == 'mayor':
                contests[contest] = prefecture_portraits(directory, manifest)
            else:
                contests[contest] = member_portraits(
                    directory, manifest, by_parish=contest == 'parish',
                    by_district=(slug, contest) == ('loja', 'council'),
                )
    return result


def render_loja_page(profile=None):
    template = TEMPLATE.read_text(encoding='utf-8')
    if sorted(TOKEN.findall(template)) != sorted(CATALOGS):
        raise ValueError('Loja page must contain one token for each catalog')

    installation = None
    if profile is not None:
        territory, installation = load_installation(profile)
        included = {'territory-data', 'installation-data', 'canton-media-data'}
        template = re.sub(r'<script id="([^"]+)" type="application/json">\{\{[^}]+\}\}</script>\n',
                          lambda match: match[0] if match[1] in included else '', template)
        template = re.sub(r'<!-- province-only -->.*?<!-- /province-only -->', '', template, flags=re.S)
        template = template.replace('Saraguro, Loja</p>', f'{installation["label"]}, {installation["province"]}</p>')

    def embed(match):
        token = match[1]
        if token == 'installation-data':
            data = installation
        elif profile is not None and token == 'territory-data':
            data = territory
        elif token == 'canton-media-data':
            data = canton_portraits(ROOT / 'catalogs', profile)
        else:
            path = ROOT / 'catalogs' / CATALOGS[token]
            data = json.loads(path.read_text(encoding='utf-8'))
            if token == 'prefecture-media-data':
                data = prefecture_portraits(path.parent, data)
        # Keep catalog strings in the JSON script, even if they contain HTML delimiters.
        return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')

    return TOKEN.sub(embed, template).encode('utf-8')


if __name__ == '__main__':
    sys.stdout.buffer.write(render_loja_page())
