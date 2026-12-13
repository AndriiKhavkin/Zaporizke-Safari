#!/usr/bin/env python3
"""Перетворює mods.list на mods/*.pw.toml (і shaderpacks/, resourcepacks/) з хешами з Modrinth.

Запуск:  python tools/resolve_mods.py            — додати нові моди, решту не чіпати
         python tools/resolve_mods.py --update   — оновити всі моди і NeoForge до найсвіжіших

Наш скрипт помічає свої файли рядком x-safari-auto = true. Файли без цієї мітки
(додані руками або через packwiz) він не чіпає і не видаляє.
"""
import json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MC, LOADER = '1.21.1', 'neoforge'
API = 'https://api.modrinth.com/v2'
UA = 'AndriiKhavkin/Zaporizke-Safari (packwiz resolver)'
DIRS = {'mod': 'mods', 'shader': 'shaderpacks', 'resourcepack': 'resourcepacks'}
LOADERS = {'mod': [LOADER], 'shader': ['iris', 'optifine', 'canvas'], 'resourcepack': ['minecraft']}
NEOFORGE_META = 'https://maven.neoforged.net/releases/net/neoforged/neoforge/maven-metadata.xml'


def http(url):
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code == 429 or e.code >= 500: time.sleep(2 + attempt * 3); continue
            raise
        except urllib.error.URLError:
            time.sleep(2 + attempt * 3)
    raise RuntimeError('не вдалося дістати ' + url)


def api(path, **params):
    q = '&'.join(k + '=' + urllib.parse.quote(json.dumps(v) if isinstance(v, list) else str(v)) for k, v in params.items())
    raw = http(API + path + ('?' + q if q else ''))
    return json.loads(raw) if raw is not None else None


def parse_list(path):
    entries = []
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.split('#', 1)[0].strip()
        if not line: continue
        side = None
        m = re.match(r'^(.*?)\s+(both|client|server)$', line)
        if m: line, side = m.group(1).strip(), m.group(2)
        entries.append({'ref': line, 'side': side, 'line': n})
    return entries


def find_project(ref):
    if ref.startswith('?'):
        name = ref[1:].strip()
        res = api('/search', query=name, limit=10,
                  facets=[['versions:' + MC], ['categories:' + LOADER, 'project_type:shader', 'project_type:resourcepack']])
        hits = (res or {}).get('hits', [])
        norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
        exact = [h for h in hits if norm(h['title']) == norm(name)]
        pick = (exact or hits or [None])[0]
        if not pick: return None
        if not exact: print(f'  ? «{name}» → взято «{pick["title"]}» ({pick["slug"]}), перевір')
        ref = pick['project_id']
    return api('/project/' + urllib.parse.quote(ref))


def pick_version(project, pinned_version=None):
    if pinned_version:
        v = api('/version/' + pinned_version)
        if v: return v
    ptype = project.get('project_type', 'mod')
    versions = api(f'/project/{project["id"]}/version', loaders=LOADERS.get(ptype, [LOADER]), game_versions=[MC]) or []
    for kind in ('release', 'beta', 'alpha'):
        for v in versions:
            if v['version_type'] == kind: return v
    return None


def auto_side(project):
    c, s = project.get('client_side'), project.get('server_side')
    if s == 'unsupported': return 'client'
    if c == 'unsupported': return 'server'
    return 'both'


def q(s): return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'


def read_pw(path):
    if not os.path.exists(path): return {}
    txt = open(path, encoding='utf-8').read()
    out = {'auto': 'x-safari-auto = true' in txt}
    m = re.search(r'\[update\.modrinth\][^\[]*?version\s*=\s*["\']([^"\']+)', txt, re.S)
    if m: out['version'] = m.group(1)
    return out


def write_pw(path, project, version, side):
    f = next((f for f in version['files'] if f.get('primary')), version['files'][0])
    body = '\n'.join([
        'name = ' + q(project['title']),
        'filename = ' + q(f['filename']),
        'side = ' + q(side),
        'x-safari-auto = true',
        'x-safari-version-number = ' + q(version['version_number']),
        '',
        '[download]',
        'url = ' + q(f['url']),
        'hash-format = "sha512"',
        'hash = ' + q(f['hashes']['sha512']),
        '',
        '[update.modrinth]',
        'mod-id = ' + q(project['id']),
        'version = ' + q(version['id']),
        '',
    ])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
    if old != body:
        open(path, 'w', encoding='utf-8', newline='\n').write(body)
        return True
    return False


def update_neoforge():
    raw = http(NEOFORGE_META)
    if not raw: return
    prefix = MC.split('.', 1)[1] + '.'          # 1.21.1 → 21.1.
    vs = [v for v in re.findall(r'<version>([^<]+)</version>', raw.decode()) if v.startswith(prefix) and '-' not in v]
    if not vs: return
    best = max(vs, key=lambda v: [int(x) for x in v.split('.')])
    pk = os.path.join(ROOT, 'pack.toml')
    s = open(pk, encoding='utf-8').read()
    s2 = re.sub(r'(neoforge\s*=\s*)"[^"]*"', r'\g<1>"' + best + '"', s)
    if s2 != s:
        open(pk, 'w', encoding='utf-8', newline='\n').write(s2)
        print('NeoForge →', best)


def main():
    update = '--update' in sys.argv
    entries = parse_list(os.path.join(ROOT, 'mods.list'))
    wanted = {}          # шлях до .pw.toml → (project, side, явно в списку)
    queue = [(e['ref'], e['side'], True, e['line']) for e in entries]
    seen, errors, changed = set(), [], 0
    while queue:
        ref, side, explicit, line = queue.pop(0)
        project = find_project(ref)
        if not project:
            (errors.append(f'рядок {line}: «{ref}» не знайдено на Modrinth') if explicit
             else print(f'  ! залежність {ref} не знайдено'))
            continue
        if project['id'] in seen:
            continue
        seen.add(project['id'])
        ptype = project.get('project_type', 'mod')
        if ptype not in DIRS:
            errors.append(f'рядок {line}: «{project["title"]}» — тип {ptype}, такий не підтримується'); continue
        path = os.path.join(ROOT, DIRS[ptype], project['slug'] + '.pw.toml')
        old = read_pw(path)
        if old and not old.get('auto'):
            print(f'  = {project["title"]}: файл зроблено вручну, не чіпаю'); continue
        version = pick_version(project, None if update else old.get('version'))
        if not version:
            msg = f'«{project["title"]}» не має версії під {LOADER} {MC}'
            (errors.append(f'рядок {line}: ' + msg) if explicit else print('  ! залежність ' + msg))
            continue
        side = side or auto_side(project)
        if write_pw(path, project, version, side):
            changed += 1
            print(f'  + {project["title"]} {version["version_number"]} [{side}]' + ('' if explicit else '  (залежність)'))
        wanted[os.path.normpath(path)] = True
        for d in version.get('dependencies', []):
            if d['dependency_type'] == 'required' and d.get('project_id'):
                queue.append((d['project_id'], None, False, line))
            elif d['dependency_type'] == 'incompatible' and d.get('project_id') in seen:
                print(f'  ! {project["title"]} несумісний з {d["project_id"]}')
    # прибрати наші файли, яких більше нема в списку
    for d in DIRS.values():
        full = os.path.join(ROOT, d)
        if not os.path.isdir(full): continue
        for fn in os.listdir(full):
            p = os.path.normpath(os.path.join(full, fn))
            if fn.endswith('.pw.toml') and p not in wanted and read_pw(p).get('auto'):
                os.remove(p); changed += 1
                print('  - прибрано', d + '/' + fn)
    if update or 'neoforge = "auto"' in open(os.path.join(ROOT, 'pack.toml'), encoding='utf-8').read():
        update_neoforge()
    print(f'Готово: змін {changed}, модів у збірці {len(wanted)}')
    if errors:
        print('\nПОМИЛКИ:'); [print('  ' + e) for e in errors]
        sys.exit(1)


if __name__ == '__main__':
    main()
