#!/usr/bin/env python3
"""Довідник ID зі справжніх jar-файлів збірки: предмети (з назвами en/uk), ачівки, споруди,
рецепти вибраних модів. Запускається вручну з Actions («Довідник ID») і кладе результат
в артефакт ids — щоб квести й скрипти посилалися лише на ID, які реально існують.
"""
import io, json, os, re, sys, urllib.request, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'dist', 'ids')
RECIPE_NS = {'mega_showdown', 'mythsandlegends', 'create', 'createcobblemonintegrations', 'cobblemon', 'create_cobblemon_integrations', 'cobblemon_create', 'createcobblemon', 'cobblebadges', 'rctmod'}


def toml_get(txt, key):
    m = re.search(r'^\s*' + key + r"\s*=\s*['\"]([^'\"]+)", txt, re.M)
    return m.group(1) if m else None


def jars():
    for d in ('mods',):
        for fn in sorted(os.listdir(os.path.join(ROOT, d))):
            p = os.path.join(ROOT, d, fn)
            if fn.endswith('.pw.toml'):
                txt = open(p, encoding='utf-8').read()
                url = toml_get(txt, 'url')
                if url and url.endswith('.jar'):
                    yield fn[:-8], url
            elif fn.endswith('.jar'):
                yield fn[:-4], 'file://' + p


def load(url):
    if url.startswith('file://'):
        return open(url[7:], 'rb').read()
    req = urllib.request.Request(url, headers={'User-Agent': 'Zaporizke-Safari dump_ids'})
    return urllib.request.urlopen(req, timeout=120).read()


def main():
    os.makedirs(OUT, exist_ok=True)
    items, advs, structs, recipes, species, langkeys, advtree = [], [], [], {}, [], [], []
    for name, url in jars():
        try:
            z = zipfile.ZipFile(io.BytesIO(load(url)))
        except Exception as e:
            print('!', name, e); continue
        langs = {}
        for f in z.namelist():
            m = re.match(r'assets/([^/]+)/lang/(en_us|uk_ua)\.json$', f)
            if m:
                try: langs.setdefault(m.group(2), {}).update(json.loads(z.read(f).decode('utf-8', 'ignore')))
                except Exception: pass
        en, uk = langs.get('en_us', {}), langs.get('uk_ua', {})
        for k, v in en.items():
            if 'quest' in name and ('task' in k or 'cobblemon_task' in k): langkeys.append(f'{k}\t{v}\t[{name}]')
            m = re.match(r'^(item|block)\.([a-z0-9_.-]+)\.([a-z0-9_/.-]+)$', k)
            if m and '.' not in m.group(3):
                items.append(f'{m.group(2)}:{m.group(3)}\t{m.group(1)}\t{v}\t{uk.get(k, "")}\t[{name}]')
        for f in z.namelist():
            m = re.match(r'data/([^/]+)/advancements?/(.+)\.json$', f)
            if m:
                title = ''
                try:
                    j = json.loads(z.read(f))
                    t = j.get('display', {}).get('title', '')
                    if isinstance(t, dict): t = en.get(t.get('translate', ''), t.get('text', t.get('translate', '')))
                    title = t
                    d = j.get('display')
                    if d:
                        ic = d.get('icon', {})
                        ic = ic.get('id', ic.get('item', '')) if isinstance(ic, dict) else ''
                        tt = d.get('title', ''); tk = tt.get('translate', '') if isinstance(tt, dict) else ''
                        tu = uk.get(tk, '') if tk else ''
                        dd = d.get('description', ''); dk = dd.get('translate', '') if isinstance(dd, dict) else ''
                        desc = en.get(dk, dd.get('text', '') if isinstance(dd, dict) else str(dd)) if isinstance(dd, (dict, str)) else ''
                        advtree.append('\t'.join([f'{m.group(1)}:{m.group(2)}', str(j.get('parent', '')), ic, str(d.get('frame', 'task')),
                                                   str(d.get('hidden', False)), str(title).replace('\t', ' '), tu.replace('\t', ' '), str(desc).replace('\t', ' ').replace('\n', ' ')]))
                except Exception: pass
                advs.append(f'{m.group(1)}:{m.group(2)}\t{title}\t[{name}]')
            m = re.match(r'data/([^/]+)/worldgen/structure/(.+)\.json$', f)
            if m: structs.append(f'{m.group(1)}:{m.group(2)}\t[{name}]')
            m = re.match(r'data/cobblemon/species/[^/]+/([a-z0-9_]+)\.json$', f)
            if m:
                try:
                    j = json.loads(z.read(f))
                    species.append('\t'.join([m.group(1), str(j.get('implemented', False)), ','.join(j.get('labels', [])), j.get('name', ''),
                                               str(j.get('primaryType', '')), str(j.get('secondaryType', '')),
                                               json.dumps(j.get('drops', {}), ensure_ascii=False, separators=(',', ':')),
                                               ','.join(e.get('result', '').split(' ')[0] for e in j.get('evolutions', []))]))
                except Exception: pass
            if 'quest' in name and f.endswith('.class') and 'task' in f.lower(): langkeys.append('class\t' + f + '\t[' + name + ']')
            m = re.match(r'data/([^/]+)/recipes?/(.+)\.json$', f)
            if m and m.group(1) in RECIPE_NS:
                try: recipes[f'{m.group(1)}:{m.group(2)}'] = json.loads(z.read(f))
                except Exception: pass
        if any(t in name for t in ('cities', 'cobbledollars', 'rctmod', 'pokenav', 'myths', 'mega-showdown')):
            rawdir = os.path.join(OUT, 'raw', name)
            for f in z.namelist():
                keep = re.match(r'assets/[^/]+/lang/(en_us|uk_ua)\.json$', f) or (f.startswith('data/') and f.endswith('.json') and
                       any(k in f for k in ('dialogue', 'npc', 'advancement', 'loot_table/chests', 'tags/worldgen/structure', 'worldgen/structure/')))
                if keep and not f.endswith('/'):
                    dst = os.path.join(rawdir, f)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    open(dst, 'wb').write(z.read(f))
        print('ok', name)
    for fn, rows in (('items.tsv', items), ('advancements.tsv', advs), ('advtree.tsv', advtree), ('structures.tsv', structs), ('species.tsv', species), ('questkeys.tsv', langkeys)):
        open(os.path.join(OUT, fn), 'w', encoding='utf-8').write('\n'.join(sorted(set(rows))) + '\n')
    json.dump(recipes, open(os.path.join(OUT, 'recipes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print(f'предметів {len(items)}, ачівок {len(advs)}, споруд {len(structs)}, рецептів {len(recipes)}')


if __name__ == '__main__':
    main()
