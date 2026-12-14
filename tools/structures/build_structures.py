#!/usr/bin/env python3
"""Генерує споруди «Запорізького сафарі» у kubejs/data/safari:
  • ruina_baby — рідкісна руїна-курган з кам'яною бабою (святилище) у степах і на луках;
  • medpunkt   — хата-медпункт, що Lithostitched додає в сільські хати.
Запуск: pip install nbtlib && python3 tools/structures/build_structures.py
"""
import json, os, random
import nbtlib
from nbtlib.tag import Compound, Int, List, String

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, 'kubejs/data/safari')
DATA_VERSION = 3955  # 1.21.1


def save_nbt(name, size, blocks):
    """blocks: dict (x,y,z) -> (name, props, nbt|None)"""
    palette, idx, out = [], {}, []
    for pos in sorted(blocks):
        n, props, nbt = blocks[pos]
        key = (n, tuple(sorted(props.items())))
        if key not in idx:
            idx[key] = len(palette)
            e = Compound({'Name': String(n)})
            if props: e['Properties'] = Compound({k: String(v) for k, v in props.items()})
            palette.append(e)
        b = Compound({'pos': List[Int]([Int(c) for c in pos]), 'state': Int(idx[key])})
        if nbt is not None: b['nbt'] = nbt
        out.append(b)
    root = Compound({'DataVersion': Int(DATA_VERSION), 'size': List[Int]([Int(s) for s in size]),
                     'palette': List[Compound](palette), 'blocks': List[Compound](out), 'entities': List[Compound]([])})
    os.makedirs(f'{DATA}/structure', exist_ok=True)
    nbtlib.File(root).save(f'{DATA}/structure/{name}.nbt', gzipped=True)
    print(name, size, len(out), 'блоків')


def jdump(path, obj):
    full = os.path.join(DATA, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    json.dump(obj, open(full, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)


# ── Руїна з кам'яною бабою ──────────────────────────────
random.seed(1891)
B = {}
S = 9  # 9×9, баба в центрі
for x in range(S):
    for z in range(S):
        d = abs(x - 4) + abs(z - 4)
        if d <= 5 and random.random() < 0.9 - d * 0.08:   # курган: камінь, мох, гравій
            B[(x, 0, z)] = (random.choice(['minecraft:mossy_cobblestone', 'minecraft:cobblestone', 'minecraft:gravel', 'minecraft:coarse_dirt', 'minecraft:mossy_stone_bricks']), {}, None)
for x in range(3, 6):
    for z in range(3, 6):
        B[(x, 0, z)] = ('minecraft:mossy_stone_bricks' if (x + z) % 2 else 'minecraft:cracked_stone_bricks', {}, None)
B[(4, 1, 4)] = ('safari:kamiana_baba', {}, None)
for (x, z) in [(1, 1), (7, 1), (1, 7), (7, 7)]:                     # зруйновані стовпці по кутах
    h = random.randint(1, 3)
    for y in range(1, h + 1):
        B[(x, y, z)] = (random.choice(['minecraft:cracked_stone_bricks', 'minecraft:mossy_stone_bricks', 'minecraft:stone_bricks']), {}, None)
    if random.random() < 0.6:
        B[(x, h + 1, z)] = ('minecraft:stone_brick_slab', {'type': 'bottom', 'waterlogged': 'false'}, None)
for _ in range(7):                                                    # уламки
    x, z = random.randint(0, 8), random.randint(0, 8)
    if (x, 1, z) not in B and abs(x - 4) + abs(z - 4) > 1:
        B[(x, 1, z)] = (random.choice(['minecraft:cobblestone_slab', 'minecraft:mossy_cobblestone_slab', 'minecraft:cobweb', 'minecraft:stone_button']),
                        {'type': 'bottom', 'waterlogged': 'false'} if 'slab' in str(x * z) else {}, None)
for (x, y, z), (n, p, _) in list(B.items()):
    if 'slab' in n and not p: B[(x, y, z)] = (n, {'type': 'bottom', 'waterlogged': 'false'}, None)
    if n == 'minecraft:stone_button': B[(x, y, z)] = (n, {'face': 'floor', 'facing': 'north', 'powered': 'false'}, None)
B[(3, 1, 4)] = ('minecraft:candle', {'candles': '3', 'lit': 'false', 'waterlogged': 'false'}, None)
B[(5, 1, 4)] = ('minecraft:flower_pot', {}, None)
save_nbt('ruina_baby', (S, 5, S), B)

jdump('worldgen/template_pool/ruina_baby.json', {
    'fallback': 'minecraft:empty',
    'elements': [{'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': 'safari:ruina_baby',
                                           'projection': 'rigid', 'processors': 'minecraft:empty'}}]})
jdump('worldgen/structure/ruina_baby.json', {
    'type': 'minecraft:jigsaw', 'start_pool': 'safari:ruina_baby', 'size': 1, 'max_distance_from_center': 16,
    'biomes': '#safari:has_ruina_baby', 'step': 'surface_structures', 'spawn_overrides': {}, 'terrain_adaptation': 'beard_thin',
    'start_height': {'absolute': 0}, 'project_start_to_heightmap': 'WORLD_SURFACE_WG', 'use_expansion_hack': False})
jdump('worldgen/structure_set/ruina_baby.json', {
    'structures': [{'structure': 'safari:ruina_baby', 'weight': 1}],
    'placement': {'type': 'minecraft:random_spread', 'spacing': 40, 'separation': 18, 'salt': 1891204517}})
jdump('tags/worldgen/biome/has_ruina_baby.json', {'values': [
    'minecraft:plains', 'minecraft:sunflower_plains', 'minecraft:savanna', 'minecraft:savanna_plateau', 'minecraft:meadow',
    'minecraft:windswept_hills', 'minecraft:windswept_savanna', 'minecraft:snowy_plains', 'minecraft:badlands']})

# ── Хата-медпункт ───────────────────────────────────────
# Підлога — незламна плитка; під лікувальною машиною — творчий мотор Create (машині потрібне обертання).
M = {}
W, D, H = 9, 8, 7      # x × z × y; вхід з боку z = D (південь), перед ним — блок-шарнір для вулиці
for x in range(W):
    for z in range(D):
        M[(x, 0, z)] = ('safari:plytka_medpunktu', {}, None)
for y in range(1, 4):
    for x in range(W):
        for z in range(D):
            edge_x, edge_z = x in (0, W - 1), z in (0, D - 1)
            if edge_x and edge_z:
                M[(x, y, z)] = ('minecraft:stripped_oak_log', {'axis': 'y'}, None)
            elif edge_x or edge_z:
                M[(x, y, z)] = ('minecraft:white_terracotta', {}, None)
for (x, z) in [(2, 0), (6, 0), (0, 3), (0, 5), (W - 1, 3), (W - 1, 5), (2, D - 1), (6, D - 1)]:   # вікна
    M[(x, 2, z)] = ('minecraft:glass_pane', {'north': 'false', 'south': 'false', 'east': 'false', 'west': 'false', 'waterlogged': 'false'}, None)
M[(4, 1, D - 1)] = ('minecraft:oak_door', {'facing': 'north', 'half': 'lower', 'hinge': 'left', 'open': 'false', 'powered': 'false'}, None)
M[(4, 2, D - 1)] = ('minecraft:oak_door', {'facing': 'north', 'half': 'upper', 'hinge': 'left', 'open': 'false', 'powered': 'false'}, None)
for (x, y) in [(4, 3), (3, 3), (5, 3)]:                                   # червоний хрест над дверима
    M[(x, y, D - 1)] = ('minecraft:red_concrete', {}, None)
for y in range(4, 7):                                                     # солом'яний дах сходинками
    inset = y - 4
    for x in range(-0 + inset, W - inset):
        for z in range(-0 + inset, D - inset):
            if x in (inset, W - 1 - inset) or z in (inset, D - 1 - inset) or y == 6:
                M[(x, y, z)] = ('minecraft:hay_block', {'axis': 'y'}, None)
M[(2, 0, 2)] = ('create:creative_motor', {'facing': 'up'}, None)
M[(2, 1, 2)] = ('cobblemon:healing_machine', {}, None)
M[(6, 1, 1)] = ('minecraft:white_bed', {'facing': 'south', 'part': 'head', 'occupied': 'false'}, None)
M[(6, 1, 2)] = ('minecraft:white_bed', {'facing': 'south', 'part': 'foot', 'occupied': 'false'}, None)
M[(1, 1, 5)] = ('minecraft:barrel', {'facing': 'up', 'open': 'false'}, None)
M[(7, 1, 5)] = ('minecraft:potted_red_tulip', {}, None)
M[(4, 3, 3)] = ('minecraft:lantern', {'hanging': 'true', 'waterlogged': 'false'}, None)
M[(1, 1, 1)] = ('minecraft:crafting_table', {}, None)
for y in range(1, H):                                                    # повітря всередині, щоб зрізати рельєф
    for x in range(W):
        for z in range(D):
            M.setdefault((x, y, z), ('minecraft:air', {}, None))
jig = Compound({'name': String('minecraft:building_entrance'), 'target': String('minecraft:empty'), 'pool': String('minecraft:empty'),
                'final_state': String('minecraft:dirt_path'), 'joint': String('rollable'),
                'placement_priority': Int(0), 'selection_priority': Int(0)})
M[(4, 0, D)] = ('minecraft:jigsaw', {'orientation': 'south_up'}, jig)
save_nbt('medpunkt', (W, H, D + 1), M)

jdump('lithostitched/worldgen_modifier/medpunkt_v_selakh.json', {
    'type': 'lithostitched:add_template_pool_elements',
    'template_pools': [f'minecraft:village/{v}/houses' for v in ('plains', 'savanna', 'taiga', 'snowy', 'desert')],
    'elements': [{'weight': 6, 'element': {'element_type': 'minecraft:single_pool_element', 'location': 'safari:medpunkt',
                                           'projection': 'rigid', 'processors': 'minecraft:empty'}}]})
