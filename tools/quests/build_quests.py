#!/usr/bin/env python3
"""Збирає книгу квестів «Запорізького сафарі»: власні розділи + перенесені з «Світла Дали».
Запуск: python3 build_quests.py <repo_safari> <repo_dali> <ids_dir>"""
import os, random, re, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import snbt
from snbt import Raw

SAFARI, DALI, IDS = sys.argv[1:4]
OUT = os.path.join(SAFARI, 'config/ftbquests/quests')
DQ = os.path.join(DALI, 'config/ftbquests/quests')
random.seed(20261214)

ITEMS = {l.split('\t')[0] for l in open(f'{IDS}/items.tsv', encoding='utf-8') if l.strip()}
ITEMS |= {'safari:' + x for x in ['zoriana_svichka', 'kvytok_mohyla', 'zrazok_dnk_mew', 'kulish', 'taranka', 'chereshnia', 'kavun', 'salamakha', 'kozatskyi_pyrih', 'pasport_trenera',
                                   'hramota_kosha', 'kleinod_bunchuk', 'kleinod_pechatka', 'pernach', 'kamiana_baba']}
ADVS = {l.split('\t')[0] for l in open(f'{IDS}/advancements.tsv', encoding='utf-8') if l.strip()} | {'safari:tck', 'safari:tck_pass', 'safari:root'} | {'safari:badges/' + b for b in ['brock', 'misty', 'lt_surge', 'erika', 'koga', 'sabrina', 'blaine', 'vosmyi', 'champion']}
STRUCTS = {l.split('\t')[0] for l in open(f'{IDS}/structures.tsv', encoding='utf-8') if l.strip()} | {'safari:ruina_baby'}
problems = []


def item_ok(i):
    return i.startswith('minecraft:') or i in ITEMS


import hashlib
def sid(*parts):
    """Стабільний ID з ключа: однаковий при кожній збірці, тож прогрес гравців не злітає."""
    v = int(hashlib.sha1('|'.join(parts).encode()).hexdigest()[:16], 16) & 0x7FFFFFFFFFFFFFFF
    s = '%016X' % v
    USED.add(s)
    return s

USED = set()
def nid():
    while True:
        s = '%016X' % random.getrandbits(63)
        if s not in USED: USED.add(s); return s


# ── перенесення з Дали ───────────────────────────────────
dali_lang = snbt.parse(open(f'{DQ}/lang/uk_ua.snbt', encoding='utf-8').read())
for f in os.listdir(f'{DQ}/chapters'):
    for m in re.finditer(r'id: "([0-9A-F]{16})"', open(f'{DQ}/chapters/{f}', encoding='utf-8').read()):
        USED.add(m.group(1))

DZHURA = sid('q', 'dzhura_done')                     # квест «Джура більше не джура» — відкриває решту
PORT = ['andezytova_doba', 'kreslennia', 'ukrzaliznytsia', 'pekelne_vidriadzhennia', 'mandry', 'svii_dtek']
DROP_TITLES = {'Будувати руками: Litematica', 'Інтерсіті Київ — Пекло', 'Посилка в пекло'}
ITEM_SWAP = {'svitlo:palianytsia': 'minecraft:bread'}
TEXT_SWAP = [('А потім — під\'єднай до них генератор з розділу «Свій ДТЕК».', 'Цього вистачить, щоб тягнути цілу покебольну фабрику.'), ('перший крок до Інтерсіті', 'перший крок до своєї фабрики'), ('Хлібозавод «Світло Дали»', 'Хлібозавод «Хортиця»'), ('«Світло Дали»', '«Запорізьке сафарі»'), ('Світло Дали', 'Запорізьке сафарі')]
DESC_OVERRIDE = {
    'Свій ДТЕК': ['Електричні покемони бігають і іскрять, а ти все ще на водяному колесі? Час на свою електростанцію.', '',
                  'Збери генератор: обертання від водяного колеса чи вітряка + магніти + котушки + щітки. Чим швидше крутиться і чим більше магнітів — тим більше енергії. Окуляри інженера покажуть, скільки виробляєш. Коли запрацює — тисни галочку.'],
    'Енергоострів': ['Двигун Стірлінга: маленький генератор у дворі, що працює від тепла. Гріє його хоч лава, хоч Чармандер, що задрімав поруч.'],
    'Генератор у дворі': ['Дизель гуде під вікном. Дизельний двигун крутить вал, поки є пальне (подавай трубою). Відпрацьоване — у глушник, якщо сусіди-Снорлакси скаржаться на шум.'],
    'Відрядження закрите': ['Фортецю пройдено, бастіон пограбовано, незерит здобуто, пальник палає синім.', '',
                            'Бухгалтерія Січі задоволена. Добові нараховано.'],
    'Збери повну лінію': None,
}
lang = {}
ported = []


def tr(s):
    for a, b in TEXT_SWAP: s = s.replace(a, b)
    return s.replace(' & ', ' і ')  # FTB: «&» + пробіл = помилка форматування


for fn in PORT:
    ch = snbt.parse(open(f'{DQ}/chapters/{fn}.snbt', encoding='utf-8').read())
    keep = []
    for qd in ch['quests']:
        qid = qd['id']
        title = dali_lang.get(f'quest.{qid}.title', '')
        if title in DROP_TITLES: continue
        tasks = []
        for t in qd.get('tasks', []):
            ty = t.get('type')
            if ty == 'item':
                iid = ITEM_SWAP.get(t['item']['id'], t['item']['id'])
                if not item_ok(iid): problems.append(f'перенос {fn}: прибрано завдання {iid}'); continue
                t['item']['id'] = iid
            elif ty == 'structure' and not (t['structure'].startswith(('minecraft:', '#minecraft:')) or t['structure'] in STRUCTS):
                problems.append(f'перенос {fn}: прибрано споруду {t["structure"]}'); continue
            elif ty == 'advancement' and t.get('advancement') not in ADVS and not str(t.get('advancement', '')).startswith('minecraft:'):
                problems.append(f'перенос {fn}: прибрано ачівку {t.get("advancement")}'); continue
            tasks.append(t)
        if not tasks: problems.append(f'перенос {fn}: прибрано квест «{title}» (нема завдань)'); continue
        qd['tasks'] = tasks
        rw = []
        for r in qd.get('rewards', []):
            if r.get('type') == 'item' and not item_ok(ITEM_SWAP.get(r['item']['id'], r['item']['id'])): continue
            if r.get('type') == 'item': r['item']['id'] = ITEM_SWAP.get(r['item']['id'], r['item']['id'])
            if r.get('type') == 'command' and re.search(r'svitlo|sd\.|bank', r.get('command', '')): continue
            rw.append(r)
        if rw: qd['rewards'] = rw
        else: qd.pop('rewards', None)
        keep.append(qd)
    ids = {q['id'] for q in keep}
    ch['quests'] = keep
    ported.append((fn, ch, ids))

all_ported = set().union(*[x[2] for x in ported])
for fn, ch, ids in ported:
    for qd in ch['quests']:
        deps = qd.get('dependencies', [])
        if deps:
            nd = [d for d in deps if d in all_ported]
            qd['dependencies'] = nd or [DZHURA]
    cid = ch['id']
    for k in (f'chapter.{cid}.title', f'chapter.{cid}.chapter_subtitle'):
        if k in dali_lang: lang[k] = dali_lang[k]
    for qd in ch['quests']:
        for k, v in dali_lang.items():
            if k.startswith(f'quest.{qd["id"]}.'): lang[k] = v
        for part in qd.get('tasks', []) + qd.get('rewards', []):
            for k, v in dali_lang.items():
                if k.startswith((f'task.{part["id"]}.', f'reward.{part["id"]}.')): lang[k] = v
        t = dali_lang.get(f'quest.{qd["id"]}.title', '')
        if t in DESC_OVERRIDE and DESC_OVERRIDE[t]: lang[f'quest.{qd["id"]}.quest_desc'] = DESC_OVERRIDE[t]
CHAPTER_SUB = {'Скоро зима. Графік відключень тепер пишеш ти.': 'Пікачу — це добре, але мідна котушка надійніша.'}
for k, v in list(lang.items()):
    if isinstance(v, list) and v and v[0] in CHAPTER_SUB: v = lang[k] = [CHAPTER_SUB[v[0]]]
for k, v in list(lang.items()):
    lang[k] = [tr(x) for x in v] if isinstance(v, list) else tr(v)

# ── конструктор власних розділів ─────────────────────────
K = {'dzhura_done': DZHURA}
CH = []


def Q(k, title, desc, tasks, rewards=(), deps=(), x=0, y=0, shape=None, size=None, optional=False, invisible=False, subtitle=None, any_dep=False, icon=None):
    return dict(k=k, title=title, desc=desc, tasks=tasks, rewards=rewards, deps=deps, x=x, y=y, shape=shape, size=size,
                optional=optional, invisible=invisible, subtitle=subtitle, any_dep=any_dep, icon=icon)


def chapter(fn, title, subtitle, icon, quests):
    for q in quests:
        K.setdefault(q['k'], sid('q', q['k']))
    CH.append(dict(fn=fn, title=title, subtitle=subtitle, icon=icon, quests=quests, id=sid('ch', fn)))


I = lambda i, n=1: ('item', i, n)
B = lambda b: ('biome', b)
S = lambda s: ('structure', s)
A = lambda a: ('advancement', a)
C = ('check',)
def CT(action, amount=1, pokemon=(), types=(), shiny=False, biome=(), tmin=0, tmax=24000, dex=''):
    return ('cobblemon', dict(action=action, amount=amount, pokemon=', '.join('cobblemon:' + p for p in pokemon),
                              pokemon_type=', '.join(types), shiny=shiny, biome=', '.join(biome), tmin=tmin, tmax=tmax, dex=dex))
XP = lambda n: ('xp', n)
R = lambda i, n=1: ('ritem', i, n)
def SAY(text): return ('cmd', 'tellraw @a [{"text":"✦ Січ: ","color":"gold","bold":true},{"text":' + json.dumps(text, ensure_ascii=False) + ',"color":"white","bold":false}]')


LEGENDS = ['articuno', 'zapdos', 'moltres', 'mew', 'mewtwo', 'lugia', 'hooh', 'regirock', 'regice', 'registeel', 'latias', 'latios',
           'kyogre', 'rayquaza', 'regigigas', 'tornadus', 'thundurus', 'landorus', 'kyurem', 'xerneas', 'zygarde', 'hoopa', 'necrozma',
           'zarude', 'zacian', 'zamazenta', 'kubfu', 'regieleki', 'regidrago', 'calyrex', 'enamorus', 'chiyu', 'eternatus', 'terapagos']

# 1. Перший день на Хортиці
chapter('pershyi_den', 'Перший день на Хортиці', 'Острів, степ, Дніпро і жодного покемона в паспорті. Поки що.', 'safari:pasport_trenera', [
    Q('start', 'Ласкаво просимо на Січ', ['Кошовий видав тобі паспорт тренера. Тепер ти офіційно джура.', '',
      'Обери стартового покемона: Cobblemon сам запропонує це при першому вході. Якщо вікно закрилось — натисни клавішу меню команди покемонів (типово M) або спитай у чаті.',
      '', 'Паспорт тримай при собі: ТЦК перевіряє документи.'],
      [CT('select_starter')], [XP(20), R('cobblemon:poke_ball', 5)], x=0, y=0, shape='gear', size=1.5),
    Q('apricorn', 'Абрикоси, але не ті', ['Абрикорни ростуть на деревах по всьому степу, кожен колір — свої покеболи.', '',
      '• Червоні — звичайні покеболи', '• Сині — великі покеболи', '• Жовті й чорні — ультраболи', '',
      'Зірвеш — посади паросток: абрикорн + кісткове борошно на верстаті дають паросток того ж кольору (або млин Create: часом два). Дикі дерева теж іноді дають паросток, коли збираєш плоди (ПКМ). Своя плантація біля хати — найкраща інвестиція.'],
      [I('cobblemon:red_apricorn', 4)], [XP(15)], deps=['start'], x=2, y=-1),
    Q('pokeball', 'Своя майстерня', ['Магазинні покеболи — для туристів. Справжній козак робить свої.', '',
      'Верстак: 4 червоні абрикорни хрестом (зверху, знизу, з боків) + у центр залізний чи мідний злиток → 4 покеболи.', '',
      'Пізніше той самий пучок абрикорнів на фабриці дасть 6 куль — див. розділ «Покебольна фабрика».'],
      [I('cobblemon:poke_ball', 8)], [XP(25), R('cobblemon:potion', 2)], deps=['apricorn'], x=4, y=-1),
    Q('catch3', 'Перша зграя', ['Ослаб покемона в бою своїм (клавіша R — вислати покемона), потім кидай покебол.', '',
      'Що менше здоров\'я в дикого — то легше впіймати. Сон і параліч теж допомагають.'],
      [CT('catch', 3)], [XP(30), R('cobblemon:poke_ball', 4)], deps=['pokeball'], x=6, y=-1),
    Q('scan', 'Перепис населення', ['Покедекс — це твій реєстр козацьких коней. Скрафти будь-який (будь-якого кольору) і проскануй ним трьох покемонів: затисни ПКМ, наведи.'],
      [CT('scan', 3)], [XP(20)], deps=['catch3'], x=8, y=-2),
    Q('pc', 'Січовий реєстр', ['Усіх козаків записують у реєстр. Усіх покемонів — у ПК.', '',
      'Рецепт: залізо по краях, скло зверху по центру, два мідні злитки посередині й унизу, гладкий камінь у нижніх кутах.'],
      [I('cobblemon:pc')], [XP(30)], deps=['start'], x=2, y=1),
    Q('healing', 'Медпункт на валу', ['Лікувальна машина на Січі — не ікона на стіні, а механізм. Їй потрібне обертання Create.', '',
      'Рецепт (змінений!): 3 мідні листи зверху, андезитовий корпус — шестерня — андезитовий корпус, андезитовий корпус — редстоун — андезитовий корпус.',
      '• Мідний лист: мідний злиток під механічним пресом (або на верстаті з молотом Create).', '• Андезитовий корпус: андезитовий сплав ПКМ по обтесаній колоді.', '',
      'Щоб машина працювала, впритул до неї має стояти вал чи шестерня, що крутиться (водяне колесо, вітряк, паровий двигун). Без обертання — «машина без струму».',
      '', 'Як запустити перше обертання — розділ «Андезитова доба».'],
      [I('cobblemon:healing_machine')], [XP(50), R('create:water_wheel'), R('create:shaft', 4)], deps=['pc'], x=4, y=1),
    Q('card', 'Картка тренера', ['Картка тренера з Radical Cobblemon Trainers показує твій ліміт рівня і підказує, де шукати ключового тренера.', '',
      'Поки не переможеш ключових тренерів, покемони не ростуть вище ліміту. Курені й значки — розділ «Шлях до Ліги».'],
      [I('rctmod:trainer_card')], [XP(20)], deps=['start'], x=2, y=3),
    Q('waystone', 'Камінь на роздоріжжі', ['Від Хортиці до плавнів далеко. Камінь шляху береже ноги й нерви.', '',
      'Активуй камінь ПКМ — і зможеш повертатися до нього з будь-якого іншого каменю. Друзі теж.'],
      [I('waystones:waystone')], [XP(30)], deps=['catch3', 'healing'], x=8, y=0),
    Q('dzhura_done', 'Джура більше не джура', ['Покеболи є, медпункт крутиться, реєстр є. Кошовий задоволений і навіть не бурчить.', '', 'Відкриваються всі інші розділи книги.'],
      [C], [XP(60), R('safari:hramota_kosha'), SAY('ще один джура став козаком. Перед ним — увесь степ.')],
      deps=['waystone', 'card'], x=10, y=0, shape='gear', size=1.5),
    Q('diia', 'Дія', ['Загинув? Після воскресіння в чат прийде витяг з Дії з координатами місця смерті — і готова точка для JourneyMap (натисни на неї в чаті).',
      '', 'Речі чекають біля надгробку (мод GraveStone): відкрий його ПКМ.'],
      [C], [XP(5)], deps=['start'], x=0, y=3, optional=True),
    Q('medpunkt', 'Медпункт у селі', ['У селах трапляються хати-медпункти з червоним хрестом. Лікувальна машина там крутиться від прихованого двигуна — лікуйся безкоштовно.', '',
      'Медпункт належить громаді: у виживанні там нічого не можна зламати, а вибухи поруч гасяться.'],
      [C], [XP(10)], deps=['start'], x=4, y=3, optional=True),
    Q('tck_pass', 'Документики покажемо?', ['На Січі з\'явились ТЦК (зелені, шиплять, виглядають як кріпери). Підходять і перевіряють документи.', '',
      '• Паспорт тренера в інвентарі — «все в порядку», і ТЦК зникає.', '• Без паспорта — 3 секунди, щоб тікати.',
      '• Іноді Резерв+ не завантажується. Тоді теж тікай.', '', 'Загубив паспорт? Рецепт: 2 папери + синій і жовтий барвники + покебол.'],
      [A('safari:tck_pass')], [XP(30)], deps=['start'], x=0, y=-2, optional=True),
    Q('tck', 'Ухилянт', ['Знешкодь ТЦК, поки він не вручив повістку. Обережно: вибухає.'],
      [A('safari:tck')], [XP(20), R('minecraft:gunpowder', 4)], deps=['tck_pass'], x=0, y=-4, optional=True),
])

# 2. Степ і плавні
TYPES_UA = [('water', 'Дніпровські', 'Водяні — у річках, озерах і на узбережжі. Вудка Cobblemon (Poké Rod) ловить їх прямо з води.', 'water_stone'),
            ('grass', 'Зелені', 'Трав\'яні — у лісах, джунглях і на луках.', 'leaf_stone'),
            ('fire', 'Вогняні', 'Вогняні — у пустелях, саванах, біля лави. Херсонський степ у серпні — саме те.', 'fire_stone'),
            ('electric', 'Громові', 'Електричні люблять грозу й рівнини. Під час грози їх помітно більше.', 'thunder_stone'),
            ('ghost', 'Нічні', 'Привиди виходять уночі — між заходом і світанком.', 'moon_stone')]
step = [Q('compass', 'Компас природи', ['Діди знаходили дорогу по зорях. Ти знаходитимеш по компасу.', '',
          'Компас природи: ПКМ — обираєш біом зі списку — стрілка веде до найближчого. Кожен біом — свої покемони, тож це головний інструмент мисливця.'],
          [I('naturescompass:naturescompass')], [XP(30)], deps=['dzhura_done'], x=0, y=0, shape='gear', size=1.5)]
for n, (ty, ua, d, stone) in enumerate(TYPES_UA):
    tasks = [CT('catch', 3, types=[ty])] if ty != 'ghost' else [CT('catch', 2, types=[ty], tmin=13000, tmax=23000)]
    step.append(Q('type_' + ty, ua + ' покемони', [d, '', 'Впіймай кількох — і отримаєш камінь еволюції їхнього типу.'],
                  tasks, [XP(30), R('cobblemon:' + stone)], deps=['compass'], x=2, y=n * 1.5 - 3))
step += [
    Q('plavni', 'Плавні', ['Великий Луг затопили, але плавні лишились. Комарі тут розміром з Венонатів. Або це і є Венонати.'],
      [B('minecraft:swamp'), CT('catch', 3, types=['bug'])], [XP(25)], deps=['compass'], x=2, y=4.5),
    Q('evolve1', 'Перша еволюція', ['Покемони еволюціонують від рівня, каменю, дружби чи обміну. Камінь — ПКМ каменем по покемону в команді.'],
      [CT('evolve', 1)], [XP(40), R('cobblemon:exp_candy_s', 2)], deps=['type_water', 'type_grass', 'type_fire'], x=4, y=-1.5),
    Q('evolve10', 'Козацький гарт', ['Десять еволюцій. Твої покемони вже не джури.'],
      [CT('evolve', 10)], [XP(80), R('cobblemon:exp_candy_m', 3)], deps=['evolve1'], x=6, y=-1.5),
    Q('dex30', 'Перепис Січі', ['Занеси до Покедекса 30 різних впійманих видів.'],
      [CT('have_registered', 30, dex='caught')], [XP(60), R('cobblemon:great_ball', 4)], deps=['type_electric', 'type_ghost', 'plavni'], x=4, y=2),
    Q('dex100', 'Великий перепис', ['Сто видів у Покедексі. Писарі Січі втомились записувати.'],
      [CT('have_registered', 100, dex='caught')], [XP(150), R('cobblemon:ultra_ball', 4)], deps=['dex30'], x=6, y=2),
    Q('scan25', 'Експедиція професора Оука', ['Професор Оук просив повний довідник — а повний довідник пишуть не з чуток.', '',
      'Проскануй Покедексом 25 покемонів (затисни ПКМ з Покедексом і наведи). Сканування записує вид навіть без ловлі.', '',
      'У місті професора Оука можна показати йому Покедекс — він оцінить твій прогрес.'],
      [CT('scan', 25)], [XP(80), R('cobblemon:exp_candy_s', 4)], deps=['scan'], x=4, y=4),
    Q('scan100', 'Польовий натураліст', ['Сто сканувань. Писарі Січі вже просять у тебе конспекти.'],
      [CT('scan', 100)], [XP(150), R('cobblemon:exp_candy_m', 3)], deps=['scan25'], x=6, y=4),
    Q('mandrivnyk', 'Чумак', ['Чумаки ходили по сіль до Криму. Ти обійшов пів світу за покемонами. Порівнянно.', '',
      'Далі — розділ «Мандри» з усіма куточками світу.'],
      [C], [XP(80), R('safari:kleinod_bunchuk')], deps=['evolve10', 'dex100'], x=8, y=0, shape='gear', size=1.5),
]
step.append(Q('hint_step', 'Камінь, що світиться зсередини', ['Чумаки розповідали: глибоко під землею трапляється руда, що світиться, як зоря. А деякі метеорити впали в степ ще за козаків…', '',
    'Знайди ключ-камінь (keystone) — і відкриється таємна глава.'],
    [A('mega_showdown:mega_showdown/mega/find_keystone')], [XP(100)], deps=['mandrivnyk'], x=10, y=0, optional=True))
chapter('step_i_plavni', 'Степ і плавні', 'Від дніпровських плавнів до гірських полонин: кожен біом — свої покемони.', 'naturescompass:naturescompass', step)

# 3. Шлях до Ліги
GYMS = [('pewter', 'brock', 'Кам\'яний курінь', 'Кам\'янець', 'кам\'яні й земляні', 'Курган скіфів посеред степу. Лідер — Брок. Бери водяних і трав\'яних.'),
        ('cerulean', 'misty', 'Дніпровський курінь', 'Вилкове', 'водяні', 'Біля води, як і годиться. Місті б\'ється водяними — тягни трав\'яних та електричних.'),
        ('vermilion', 'lt_surge', 'Громовий курінь', 'Одеса', 'електричні', 'Лейтенант Серж і його блискавки. Земляні покемони не бояться струму.'),
        ('celadon', 'erika', 'Садовий курінь', 'Київ', 'трав\'яні', 'Еріка доглядає сад, як баба Ганна город. Вогонь, лід і політ — і город загине.'),
        ('fuchsia', 'koga', 'Курінь отруйників', 'Батурин', 'отруйні', 'Кога — ніндзя-отруйник. Психічні й земляні йому не до смаку.'),
        ('saffron', 'sabrina', 'Курінь характерників', 'Харків', 'психічні', 'Сабріна читає думки, як справжній характерник. Темні й привиди — її слабке місце.'),
        ('cinnabar', 'blaine', 'Вогняний курінь', 'Кривий Ріг', 'вогняні', 'Блейн серед вогню й диму. Вода, каміння і земля гасять будь-яку пожежу.')]
liga = [Q('explorer', 'Намагнічений компас', ['Курені стоять по всьому світу — і в містах (Cities and Structures), і окремими стадіонами (RGS). Годиться будь-який.', '',
          'Компас дослідника: ПКМ → обери місто ccs:… (наприклад ccs:pewter — Кам\'янець) або стадіон rgs:… → компас вкаже напрям і відстань.', '',
          'Картка тренера світиться біля ключового тренера й підказує, кого бити наступним.'],
          [I('explorerscompass:explorerscompass')], [XP(30), R('cobblemon:potion', 4)], deps=['dzhura_done', 'card'], x=0, y=0, shape='gear', size=1.5),
        Q('first_duel', 'Перший двобій', ['Тренери ходять по світу самі. Підійди, ПКМ — і бій. Переможи будь-кого.'],
          [A('rctmod:trainers/defeat_any')], [XP(30)], deps=['explorer'], x=0, y=2)]
prev = 'first_duel'
for n, (gym, leader, name, city, types, desc) in enumerate(GYMS):
    k = 'gym_' + leader
    liga.append(Q(k, name, [desc, '', f'1. Знайди курінь: місто {city} (ccs:{gym}) або стадіон rgs:{gym}_gym.', f'2. Переможи лідера (покемони: {types}) — значок зараховується за будь-якого з двох.'],
                  [S(f'#safari:kurin_{gym}'), A(f'safari:badges/{leader}')],
                  [XP(80 + n * 20), R('cobblemon:exp_candy_m' if n < 4 else 'cobblemon:exp_candy_l', 2 + n // 2),
                   SAY(f'значок «{name}» здобуто!')], deps=[prev], x=2 + n * 2, y=(n % 2) * 2 - 1))
    prev = k
liga += [
    Q('gym_giovanni', 'Восьмий курінь', ['Восьмий значок дає або Джованні (RCT, приходить сам, коли ти готовий — картка підкаже), або Клер, драконова лідерка міста Яремче (ccs:viridian) чи стадіону rgs:blackthorn_gym.'],
      [A('safari:badges/vosmyi')], [XP(250), R('cobblemon:ultra_ball', 8)], deps=[prev], x=16, y=0),
    Q('liga', 'Буковель', ['Вершина для тренерів: місто Буковель (ccs:indigo_plateau) або стадіон Ліги rgs:kanto_league.'],
      [S('#safari:liga')], [XP(200)], deps=['gym_giovanni'], x=18, y=0),
    Q('champion', 'Гетьман Ліги', ['Переможи Елітну четвірку й чемпіона — в Буковелі чи в Лізі RGS. Січ обере тебе гетьманом покемонів.'],
      [A('safari:badges/champion')], [XP(600), R('safari:kleinod_pechatka'), SAY('на Січі новий гетьман Ліги! Покемони салютують.')],
      deps=['liga'], x=20, y=0, shape='gear', size=2.0),
    Q('rocket', 'Банда «Ракета»', ['Ракетники крадуть покемонів по всьому степу. Розжени їх усіх.'],
      [A('rctmod:trainers/defeat_all_team_rocket')], [XP(200)], deps=['gym_erika'], x=8, y=3, optional=True),
]
liga.append(Q('hint_liga', 'Сильніший за чемпіона?', ['Гетьман Ліги — ще не межа. Кажуть, є покемони, що перетворюються посеред бою: від каменя на браслеті, кристала чи дивної енергії.', '',
    'Знайди метеорит мега-сили або ключ-камінь — і відкриється таємна глава.'],
    [A('mega_showdown:mega_showdown/mega/find_raw_megastone')], [XP(200)], deps=['champion'], x=22, y=0, optional=True))
chapter('shliakh_do_lihy', 'Шлях до Ліги', 'Від куреня до куреня зі значками в кишені. Як в аніме, тільки по-козацьки.', 'rctmod:trainer_card', liga)

# 4. Покебольна фабрика
fab = [
    Q('f_start', 'Покебольна фабрика', ['Верстак — для джур. Фабрика робить кулі швидше, дешевше і кращі.', '',
      'Що треба вміти з Create (розділ «Андезитова доба»): механічний прес, басейн, пилка, розгортач (deployer), конвеєр.', '',
      'Звичайна схема кулі: ВЕРХ (з абрикорнового листа) + НИЗ (з металевого листа) → розгортач з\'єднує їх у готовий покебол.'],
      [I('create:mechanical_press')], [XP(40)], deps=['dzhura_done'], x=0, y=0, shape='gear', size=1.5),
    Q('f_sheet', 'Абрикосовий лист', ['Механічний прес над басейном пресує все, що в басейні (це «ущільнення»).', '', '4 червоні абрикорни в басейні → 6 листів червоного абрикорна.'],
      [I('createcobblemonintegrations:red_apricorn_sheet', 6)], [XP(20)], deps=['f_start'], x=2, y=-1),
    Q('f_top', 'Верх кулі', ['Прес над депо чи конвеєром (не над басейном!): лист червоного абрикорна → верх покебола.'],
      [I('createcobblemonintegrations:pokeball_top', 6)], [XP(20)], deps=['f_sheet'], x=4, y=-1),
    Q('f_blank', 'Заготовка низу', ['Мідний злиток під пресом → мідний лист.', 'Механічна пилка (на конвеєрі чи депо): мідний лист → 6 заготовок низу.'],
      [I('createcobblemonintegrations:basic_bottom_blank', 6)], [XP(20)], deps=['f_start'], x=2, y=1),
    Q('f_bottom', 'Низ кулі', ['Прес: заготовка низу → низ покебола.'],
      [I('createcobblemonintegrations:pokeball_bottom', 6)], [XP(20)], deps=['f_blank'], x=4, y=1),
    Q('f_ball', 'Складання', ['Розгортач (deployer) тримає верх кулі й «ставить» його на низ, що лежить на депо чи їде конвеєром → покебол.', '',
      'Підказка: заповнюй руку розгортача лійкою з скрині з верхами — і він працює без зупинки.'],
      [I('cobblemon:poke_ball', 16)], [XP(40)], deps=['f_top', 'f_bottom'], x=6, y=0),
    Q('f_line', 'Конвеєр Січі', ['Збери повну лінію: абрикорни → басейн з пресом → прес → розгортач; мідь → прес → пилка → прес. Нехай кулі сиплються в скриню.',
      '', 'З 4 абрикорнів верстак дає 4 кулі, фабрика — 6.'],
      [I('cobblemon:poke_ball', 128)], [XP(100), R('createcobblemonintegrations:great_ball_top', 4)], deps=['f_ball'], x=8, y=0, shape='gear', size=1.25),
    Q('f_great_sheet', 'Гаряче пресування', ['Великі покеболи на верстаті більше не крафтяться — лише з фабрики.', '',
      'Басейн з пресом, але під басейном — пальник з блейзом (blaze burner), що горить: 2 червоні + 2 сині абрикорни → 6 листів великого покебола.',
      'Пальник: порожній пальник ПКМ по блейзу в Незері (або по спавнеру). Годуй його вугіллям чи дровами.'],
      [I('createcobblemonintegrations:great_ball_sheet', 6)], [XP(40)], deps=['f_line'], x=10, y=-1),
    Q('f_reinforced', 'Армований низ', ['Залізний лист (прес по залізному злитку) → пилка → 6 армованих заготовок → прес → армований низ.'],
      [I('createcobblemonintegrations:reinforced_ball_bottom', 6)], [XP(40)], deps=['f_line'], x=10, y=1),
    Q('f_great', 'Великий покебол', ['Прес: лист великого покебола → верх великого покебола.', 'Розгортач: верх великого + армований низ → великий покебол.'],
      [I('cobblemon:great_ball', 16)], [XP(60)], deps=['f_great_sheet', 'f_reinforced'], x=12, y=0),
    Q('f_advanced', 'Золоте серце', ['Золотий лист (прес по золотому злитку) → пилка → 6 вдосконалених заготовок → прес → вдосконалений низ.'],
      [I('createcobblemonintegrations:advanced_ball_bottom', 4)], [XP(60)], deps=['f_great'], x=14, y=-1),
    Q('f_ultra', 'Ультрабол', ['Рецепт змінено: верстак, як звичайний ультрабол (чорні абрикорни зверху й знизу, жовті з боків), але в центр — вдосконалений низ з фабрики. → 4 ультраболи.'],
      [I('cobblemon:ultra_ball', 8)], [XP(80)], deps=['f_advanced'], x=16, y=-1),
    Q('f_master', 'Майстербол', ['Мрія кожного тренера. Ловить будь-кого.', '', 'Надгаряче ущільнення (пальник, нагодований блейзовим тортом): 2 незеритові злитки + 2 панцирі шалкера → лист майстербола → прес → верх.',
      'Низ — майстерний: шукай рецепт у JEI. Розгортач з\'єднує.'],
      [I('cobblemon:master_ball')], [XP(500)], deps=['f_ultra'], x=18, y=-1, optional=True),
    Q('f_leek', 'Лікувальний порей', ['Порей (medicinal leek) росте біля води. Це основа всіх ліків.'],
      [I('cobblemon:medicinal_leek', 8)], [XP(20)], deps=['f_start'], x=2, y=3),
    Q('f_brew', 'Лікувальне варево', ['Змішувач над басейном: 250 мБ води (насосом чи відром) + порей → 250 мБ лікувального варева. Без нагріву.'],
      [I('createcobblemonintegrations:medicinal_brew_bucket')], [XP(30)], deps=['f_leek'], x=4, y=3),
    Q('f_potion_fluid', 'Зілля в трубах', ['Гарячий змішувач (пальник під басейном): варево + орандова ягода → рідке зілля.', 'Ситрусова ягода замість орандової — гіперзілля.'],
      [I('createcobblemonintegrations:cobblemon_potion_bucket')], [XP(40)], deps=['f_brew'], x=6, y=3),
    Q('f_potion', 'Аптека Січі', ['Дозатор (spout) над депо чи конвеєром наливає 250 мБ у порожню пляшку → зілля.'],
      [I('cobblemon:potion', 16), I('cobblemon:super_potion', 8)], [XP(60)], deps=['f_potion_fluid'], x=8, y=3),
    Q('f_candy', 'Цукерки досвіду', ['Гарячий змішувач: 2 самородки досвіду Create + цукор → мала цукерка досвіду.', 'Самородки досвіду: розгортач чи дробарка з деяких руд, або подрібнення.'],
      [I('cobblemon:exp_candy_xs', 8)], [XP(40)], deps=['f_potion_fluid'], x=10, y=3),
    Q('f_rare', 'Рідкісна цукерка', ['Надгаряче змішування: 2 великі цукерки досвіду + золоте яблуко → рідкісна цукерка (+1 рівень).'],
      [I('cobblemon:rare_candy')], [XP(100)], deps=['f_candy'], x=12, y=3, optional=True),
    Q('f_fossil', 'Юрський період', ['Аналізатор скам\'янілостей і резервуар відновлення теж працюють лише від обертання Create поруч.', '',
      'Скам\'янілості — в археологічних місцях і під землею. Оживи хоч одну.'],
      [A('cobblemon:geological/resurrect_pokemon')], [XP(120)], deps=['f_potion'], x=14, y=3, optional=True),
    Q('f_steam', 'Фабрика на парі', ['Повна фабрика їсть багато навантаження. Водяні колеса не тягнуть — став паровий двигун (розділ «Андезитова доба», котел).'],
      [I('create:steam_engine')], [XP(60)], deps=['f_line'], x=8, y=-2),
    Q('f_done', 'Завод «Мотор Січ»', ['Кулі, ліки й цукерки сходять з конвеєра. Січ забезпечена на роки вперед.'],
      [C], [XP(200), R('safari:kleinod_bunchuk')], deps=['f_ultra', 'f_potion', 'f_steam'], x=16, y=1.5, shape='gear', size=1.5),
]
chapter('pokebolna_fabryka', 'Покебольна фабрика', 'Create × Cobblemon: кулі, ліки й цукерки з конвеєра.', 'cobblemon:great_ball', fab)

# 4б. Скарбниця Коша — сховища: торби, Create-логістика, покемони-скарбники
chapter('skarbnytsia', 'Скарбниця Коша', 'Січ трималася не лише на шаблі, а й на скарбниці. Твоя база — теж.', 'create:item_vault', [
    Q('kosh', 'Військовий скарб', ['У Запорізькій Січі була військова скарбниця: гроші, порох, клейноди — усе під замком і на обліку.', '',
      'У тебе буде так само, тільки замість пороху — ягоди, абрикорни, кістки й три сотні каменів еволюції.', '',
      'Скрині — для джур. Цей розділ — про те, як зробити так, щоб речі самі знали, куди їм іти.'],
      [C], [XP(10)], deps=['dzhura_done'], x=0, y=0, shape='gear', size=1.5, icon='create:item_vault'),
    Q('torba', 'Торба чумака', ['Чумаки ходили з возами, ти ходиш з торбою. Рюкзак (Sophisticated Backpacks) носиться на спині й відкривається клавішею B.'],
      [I('sophisticatedbackpacks:backpack')], [XP(20)], deps=['kosh'], x=2, y=-2),
    Q('torba_pickup', 'Мяут на зарплаті', ['Мяут із здібністю «Підбирання» тягне все блискуче. Покращення-магніт робить те саме для твоєї торби: усе з землі саме летить у рюкзак.', '',
      'Порада: підбирай Мяута в команду — і дивись, що він приносить після бою.'],
      [I('sophisticatedbackpacks:magnet_upgrade')], [XP(40)], deps=['torba'], x=4, y=-2),
    Q('torba_big', 'Залізна торба', ['Більше місця. Рюкзак покращується прямо на верстаті — речі всередині лишаються.'],
      [I('sophisticatedbackpacks:iron_backpack')], [XP(40)], deps=['torba'], x=4, y=-3, optional=True),
    Q('vault', 'Скарбниця', ['Сховище Create (item vault) — велика залізна скриня, що росте: постав кілька поруч — і вони зіллються в одну. До 3×3×9 блоків одним сховищем.', '',
      'Лійками й жолобами речі туди заходять і звідти виходять самі.'],
      [I('create:item_vault', 4)], [XP(50)], deps=['kosh'], x=2, y=0),
    Q('funnel', 'Лійки', ['Андезитова лійка бере по одному предмету, латунна — скільки скажеш і з фільтром. Постав на сховище — і ось тобі вхід.'],
      [I('create:andesite_funnel', 4), I('create:brass_funnel', 2)], [XP(30)], deps=['vault'], x=4, y=0),
    Q('chute', 'Розумний жолоб', ['Розумний жолоб пропускає лише те, що в фільтрі. Ягоди — до кухні, кістки — до дробарки, покеболи — до тебе.'],
      [I('create:smart_chute')], [XP(30)], deps=['funnel'], x=6, y=-1),
    Q('arm', 'Механічна рука', ['Рука бере з одного місця й кладе в інше. Ідеальний писар: не п\'є, не бреше, не бере хабарів.'],
      [I('create:mechanical_arm')], [XP(40)], deps=['funnel'], x=6, y=1),
    Q('switch', 'Сторож скарбниці', ['Перемикач заповненості дає сигнал редстоуну, коли сховище майже повне чи майже порожнє. Можна зупинити ферму, коли ягід досить.', '',
      'Дошка показу (display board) напише на стіні, скільки чого лежить.'],
      [I('create:stockpile_switch'), I('create:display_board')], [XP(40)], deps=['chute'], x=8, y=-1),
    Q('packager', 'Пакувальник', ['Create 6 уміє пакувати речі в коробки з адресою. Пакувальник бере вміст сховища і робить посилку.', '',
      'Адресу пишеш на табличці (або в пакувальнику) — і коробка знає, куди їй.'],
      [I('create:packager'), I('create:cardboard_block')], [XP(50)], deps=['funnel'], x=6, y=3),
    Q('frogport', 'Жаба-листоноша', ['Жаб\'ячий порт ловить коробки язиком із ланцюгового конвеєра й відправляє далі. Фрогадієр дивиться на це з професійною заздрістю.', '',
      'Ланцюговий конвеєр натягується між валами — і посилки їдуть над головою по всій базі.'],
      [I('create:package_frogport'), I('create:chain_conveyor', 4)], [XP(60)], deps=['packager'], x=8, y=3),
    Q('ticker', 'Писар Коша', ['Зв\'язок складу і табло складу: підходиш до табло — бачиш усе, що є в усіх сховищах мережі, замовляєш — і пакувальники складають посилку тобі під ноги.', '',
      'Справжня козацька бюрократія, тільки працює.'],
      [I('create:stock_link'), I('create:stock_ticker')], [XP(100)], deps=['frogport', 'switch'], x=10, y=1, shape='hexagon', size=1.2),
    Q('requester', 'Замовлення без людей', ['Редстоун-замовник сам кидає заявку на склад за сигналом, а фабричний датчик стежить, щоб на виробництві всього вистачало. База, що годує себе сама.'],
      [I('create:redstone_requester'), I('create:factory_gauge')], [XP(120), R('cobblemon:exp_candy_m', 2)], deps=['ticker'], x=12, y=1),
    Q('gimmighoul', 'Скарбник', ['Гіммігул живе в скринях і стереже монети. Подейкують, що в старих скарбницях Коша досі сидить один такий.', '',
      'Спіймай Гіммігула — нехай охороняє вже твою скарбницю.'],
      [CT('catch', 1, pokemon=['gimmighoul'])], [XP(150), R('minecraft:gold_block', 2)], deps=['vault'], x=2, y=2, optional=True),
    Q('gholdengo', 'Золотий гетьман', ['999 монет Гіммігула — і він стане Голденго. Золотий покемон для золотої скарбниці.'],
      [CT('catch', 1, pokemon=['gholdengo'])], [XP(300), R('safari:kleinod_pechatka')], deps=['gimmighoul'], x=2, y=4, optional=True),
    Q('kosh_done', 'Скарбник Коша', ['Речі знають свої місця, посилки літають, табло рахує. Тепер ти не накопичуєш — ти ведеш господарство.'],
      [C], [XP(150), R('safari:kleinod_bunchuk')], deps=['requester'], x=14, y=1, shape='gear', size=1.5, icon='create:stock_ticker'),
])

# 4в. Щоденник пригод — дзеркало ачівок модів (назви й описи бере з самих ачівок)
from adv_hints import HINTS as ADV_HINTS
ADVTREE = {}
for l in open(f'{IDS}/advtree.tsv', encoding='utf-8'):
    c = l.rstrip('\n').split('\t')
    if len(c) >= 8: ADVTREE[c[0]] = dict(parent=c[1], icon=c[2], frame=c[3], hidden=c[4] == 'True', en=c[5], uk=c[6], desc=c[7])


def adv_chapter(fn, title, sub, icon, ns, intro):
    nodes = {k: v for k, v in ADVTREE.items() if k.split(':')[0] == ns and k in ADVS}
    kids = {}
    for k, v in nodes.items(): kids.setdefault(v['parent'] if v['parent'] in nodes else '', []).append(k)
    for v in kids.values(): v.sort()
    pos, row = {}, [0]
    def place(k, depth):
        ch = kids.get(k, [])
        if not ch: pos[k] = (depth, row[0]); row[0] += 1; return pos[k][1]
        ys = [place(c, depth + 1) for c in ch]
        pos[k] = (depth, (ys[0] + ys[-1]) / 2); return pos[k][1]
    for r in kids.get('', []): place(r, 0); row[0] += 0.5
    qs = []
    for k, (dx, dy) in pos.items():
        v = nodes[k]
        ic = v['icon'] if v['icon'] and v['icon'] != 'cobblemon:pokemon_model' and item_ok(v['icon']) else 'cobblemon:poke_ball'
        shape = {'challenge': 'octagon', 'goal': 'diamond'}.get(v['frame'])
        root = v['parent'] not in nodes
        hint = ADV_HINTS.get(k, [])
        qs.append(Q('adv_' + k.replace(':', '_').replace('/', '_'), v['uk'], (intro + [''] + hint if root and hint else intro if root else hint),
                    [A(k)], [XP(15 if v['frame'] == 'task' else 60)], deps=(['adv_' + v['parent'].replace(':', '_').replace('/', '_')] if not root else []),
                    x=dx * 1.6, y=dy * 1.2, shape='gear' if root else shape, size=1.4 if root else None, optional=v['hidden'], icon=ic))
    chapter(fn, title, sub, icon, qs)


adv_chapter('shchodennyk', 'Щоденник тренера', 'Усі досягнення Cobblemon — тепер і в книзі.', 'cobblemon:pokedex_red', 'cobblemon',
            ['Досягнення самого Cobblemon: ловля, ягоди, зілля, скам\'янілості, ТМ. Виконуються самі, коли граєш, — тут лише видно, що лишилось.'])
adv_chapter('svyatyni', 'Мапа святинь', 'Вежі, храми й руїни, де ховаються легенди.', 'minecraft:spyglass', 'cobblemonextrastructures',
            ['Споруди Extra Structures: Дзвонова вежа, Небесний стовп, гробниці големів, дім майстра покеболів Курта. Знайди — і запис з\'явиться сам.'])
adv_chapter('lehendarni_pamiatky', 'Легендарні пам\'ятки', 'Сліди, ключі й п\'єдестали Legendary Monuments.', 'legendarymonuments:arc_phone', 'legendarymonuments',
            ['Legendary Monuments: свій шлях до кожної легенди — сліди, флейти, ланцюги, кокони й п\'єдестали. Телефон Arc Phone підкаже, що далі.'])

# 5. Козацька кухня
chapter('kozatska_kukhnia', 'Козацька кухня', 'Голодний козак — не козак. Голодний покемон — теж.', 'safari:kulish', [
    Q('pot', 'Казан', ['Без казана нема куліша. Казан Farmer\'s Delight: залізо, дерев\'яна лопатка, відро води.'],
      [I('farmersdelight:cooking_pot')], [XP(25)], deps=['dzhura_done'], x=0, y=0, shape='gear', size=1.5),
    Q('taranka', 'Тараня', ['Закопти тріску чи лосося в коптильні (або вентилятором Create крізь багаття) — вийде тараня.'],
      [I('safari:taranka', 4)], [XP(20)], deps=['pot'], x=2, y=-1),
    Q('kulish', 'Куліш', ['Верстак: миска + пшениця + свинина + морква + печена картопля.', 'Або на Create: гарячий змішувач з тими ж інгредієнтами (миску тоді не треба).'],
      [I('safari:kulish')], [XP(30)], deps=['pot'], x=2, y=0),
    Q('salamakha', 'Саламаха', ['Найпростіша козацька їжа: миска + хліб + пшениця + бурий гриб.'],
      [I('safari:salamakha')], [XP(25)], deps=['pot'], x=2, y=1),
    Q('chereshnia', 'Черешня з Мелітополя', ['Листя вишні + солодкі ягоди → 4 черешні. Найкраща черешня у світі. Без суперечок.'],
      [I('safari:chereshnia', 8)], [XP(20)], deps=['taranka', 'kulish', 'salamakha'], x=4, y=0),
    Q('pyrih', 'Пиріг «Січовий»', ['Три черешні зверху, пшениця — яйце — пшениця знизу → 2 пироги.'],
      [I('safari:kozatskyi_pyrih', 2)], [XP(40)], deps=['chereshnia'], x=6, y=0),
    Q('vechornytsi', 'Вечорниці', ['Після заходу сонця збирайтеся біля палаючого багаття (до 6 блоків). Хто прийде — регенерація й удача на ніч, а якщо біля одного багаття двоє і більше — ще й сила.', '',
      'Тисни галочку, коли відгуляєш перші вечорниці.'],
      [C], [XP(60), R('safari:kozatskyi_pyrih', 4)], deps=['pyrih'], x=8, y=0),
])

# 6. Легенди Хортиці
ML = 'mythsandlegends:'
KEYS = 'Ключі легенд (Myths and Legends) лежать у скринях споруд, руїн і данжів. /mal items — що вже маєш. /rytual з ключем у руці — чого бракує. Крім ритуалів, по світу стоять святилища легенд: Дзвонова вежа, Небесний стовп, храми титанів, острів у небі, п\'єдестали (Legendary Monuments і Extra Structures). Компас дослідника знайде їх за назвою.'
GROUPS = [
 ('nebo', 'Небо і грози', 'minecraft:lightning_rod', ['Ті, хто живе в хмарах і гримить над степом.'], [
   ('rayquaza', 'Рейкваза', ML + 'jade_orb', 'Нефритова сфера', ['Небесний змій ніколи не спускається на землю. Значить, тобі доведеться піднятися до нього.'],
    'Збудуй вежу чи знайди вершину до самих хмар (висота 192+). Стань на землю в хмарах із Нефритовою сферою в руці й простій 5 секунд.'),
   ('zapdos', 'Запдос', 'minecraft:trident', 'тризуб', ['Козаки казали: блискавка не б\'є двічі в одне місце. Запдос з ними не згоден.'],
    'Постав мідний громовідвід. У грозу дочекайся, поки блискавка влучить у нього, — тримай тризуб при собі (в інвентарі) не далі 32 блоків. Тризуб із «Каналізуванням» допоможе покликати блискавку самому.'),
   ('thundurus', 'Тандурус', ML + 'reveal_glass', 'Дзеркало правди', ['Один із Сил природи. Ганяє грози над горами.'],
    'Гроза, висота 120+ і відкрите небо. Тримай Дзеркало правди 10 секунд.'),
   ('tornadus', 'Торнадус', ML + 'reveal_glass', 'Дзеркало правди', ['Брат Тандуруса, господар вітрів.'],
    'У дощ злети на елітрах і тримай Дзеркало правди в руці 5 секунд польоту.'),
   ('regieleki', 'Реджиелекі', ML + 'plasma_tablet', 'Плазмова табличка', ['Титан струму, що спить під метеоритним полем бою.'],
    'Знайди руїни метеоритного поля бою (cobblemon:ruins/meteor_battleground_ruins). У грозу тримай Плазмову табличку 10 секунд.'),
 ]),
 ('voda', 'Вода і лід', 'minecraft:blue_ice', ['Ті, хто ховається в глибинах і льодах.'], [
   ('lugia', 'Лугія', ML + 'silver_wing', 'Срібне крило', ['Охоронниця морів, що зимує серед крижаних вершин.'],
    'Крижані чи зубчасті вершини, засніжені схили або крижані шпилі. Уночі тримай Срібне крило 10 секунд.'),
   ('kyogre', 'Кайогр', ML + 'blue_orb', 'Синя сфера', ['Володар морів спить у затоплених печерах під землею.'],
    'Знайди підземне озеро (нижче висоти 40, без неба над головою). Стань у воду й тримай Синю сферу 10 секунд.'),
   ('articuno', 'Артікуно', 'minecraft:blue_ice', 'блакитний лід (витрачається)', ['Крижаний птах прилітає до старих вівтарів, коли падає сніг.'],
    'Руїни крижаного вівтаря (cobblemon:ruins/frozen_altar_ruins), снігопад. Тримай блакитний лід 10 секунд — він розсиплеться.'),
   ('regice', 'Реджайс', ML + 'ice_tablet', 'Крижана табличка', ['Титан льоду. Кажуть, іглу будували на його честь.'],
    'Зайди в іглу й тримай Крижану табличку 10 секунд.'),
   ('kyurem', 'Кюрем', ML + 'dna_splicer', 'ДНК-з\'єднувач', ['Порожня оболонка дракона, що чекає на свою другу половину.'],
    'Крижані шпилі вночі. Тримай ДНК-з\'єднувач 10 секунд.'),
   ('latias', 'Латіас', ML + 'eon_ticket', 'Квиток «Еон»', ['Червоний дракон-невидимка любить захід сонця над морем.'],
    'Пляж на заході сонця. Тримай Квиток «Еон» 10 секунд.'),
   ('latios', 'Латіос', ML + 'eon_ticket', 'Квиток «Еон»', ['Синій брат Латіас виходить лише під повним місяцем.'],
    'Пляж уночі повного місяця. Тримай Квиток «Еон» 10 секунд.'),
 ]),
 ('zemlia', 'Земля і руїни', ML + 'ancient_tablet', ['Титани, мечі й ті, хто тренується серед руїн. Старі зруйновані села — це руїни Cobblemon.'], [
   ('regirock', 'Реджирок', ML + 'stone_tablet', 'Кам\'яна табличка', ['Кам\'яний титан пустель.'],
    'Пустельна піраміда або руїни під пекучим сонцем (sunscorched_shaded_ruins). Кам\'яна табличка, 10 секунд.'),
   ('registeel', 'Реджистіл', ML + 'steel_tablet', 'Сталева табличка', ['Сталевий титан, викуваний у старій кузні.'],
    'Руїни затопленої кузні (submerged_forge_ruins). Сталева табличка, 10 секунд.'),
   ('regidrago', 'Реджидраго', ML + 'scaly_tablet', 'Луската табличка', ['Титан у формі драконячої голови.'],
    'Руїни повалених колон (toppled_pillars_ruins). Луската табличка, 10 секунд.'),
   ('regigigas', 'Реджигігас', ML + 'ancient_tablet', 'Стародавня табличка', ['Велетень, що тягнув континенти. Прокинеться лише для того, хто розбудив трьох малих титанів.'],
    'Спершу впіймай Реджирока, Реджайса й Реджистіла. Потім — стародавній поміст (ancient_dais_ruins) і Стародавня табличка 15 секунд.'),
   ('zacian', 'Зашіан', ML + 'rusted_sword', 'Іржавий меч', ['Герой-вовк, що колись врятував край від біди.'],
    'Випробувальні камери (trial chambers). Іржавий меч, 10 секунд.'),
   ('zamazenta', 'Замазента', ML + 'rusted_shield', 'Іржавий щит', ['Сестра Зашіана, що тримала щит.'],
    'Випробувальні камери. Іржавий щит, 10 секунд.'),
   ('kubfu', 'Кубфу', ML + 'kubfus_band', 'Пов\'язка Кубфу', ['У закинутих селах хтось досі тренується на світанку.'],
    'Закинуте село — руїни центру містечка чи хат (deserted_town_center_ruins, deserted_house_ruins). Пов\'язка Кубфу, 10 секунд.'),
   ('landorus', 'Ландорус', ML + 'reveal_glass', 'Дзеркало правди', ['Третій із Сил природи, господар родючої землі.'],
    'Бедленд на світанку. Дзеркало правди, 10 секунд.'),
 ]),
 ('lis', 'Ліси й сади', ML + 'sapling_of_life', ['Ті, хто живе серед квітів, лоз і снігів.'], [
   ('xerneas', 'Ксернеас', ML + 'sapling_of_life', 'Саджанець життя', ['Дерево життя, що прокидається серед квітів.'],
    'Руїни старого саду (old_garden_ruins) будь-коли або квітковий ліс на світанку. Саджанець життя, 10 секунд.'),
   ('zarude', 'Заруд', ML + 'zarudes_cape', 'Плащ Заруда', ['Мавпа-розбійник із нічних джунглів.'],
    'Джунглі вночі. Плащ Заруда, 10 секунд.'),
   ('calyrex', 'Калірекс', ML + 'reins_of_unity', 'Віжки єднання', ['Король урожаю, що мандрує засніженими лісами.'],
    'Засніжена тайга, гай чи сніжна рівнина. Віжки єднання, 10 секунд.'),
   ('enamorus', 'Енаморус', ML + 'reveal_glass', 'Дзеркало правди', ['Четверта з Сил природи, весна і кохання.'],
    'Вишневий гай уночі повного місяця. Дзеркало правди, 10 секунд.'),
   ('hooh', 'Хо-Ох', ML + 'rainbow_wing', 'Райдужне крило', ['Птах, що з\'являється разом із веселкою після дощу.'],
    'Дочекайся кінця дощу. На світанку (до 3 хвилин після дощу), під відкритим небом тримай Райдужне крило 5 секунд.'),
 ]),
 ('hlybyny', 'Таємниці глибин', ML + 'dr_fujis_diary', ['Лабораторії, кристали й ті, кого створила наука.'], [
   ('mew', 'Мю', ML + 'dr_fujis_diary', 'Щоденник доктора Фудзі', ['Найдавніший покемон. Ховається там, де люди давно забули дорогу.'],
    'Підземна фортеця (стронгхолд). Тримай Щоденник доктора Фудзі 15 секунд.'),
   ('mewtwo', 'Мьюту', 'safari:zrazok_dnk_mew', 'Зразок ДНК Мю', ['Створений людьми з ДНК Мю. Лабораторія — твоя фабрика.'],
    'Зразок ДНК Мю трапляється у скринях стародавніх міст, бібліотек фортець, пірамід і данжів. Постав машину злиття генів (інкубатор Cobbreeding) з обертанням Create і ПКМ по ній зі зразком у руці.'),
   ('terapagos', 'Терапагос', ML + 'prismatic_shell', 'Тера-мушля', ['Кристалічна черепаха, що співає в аметистових жеодах.'],
    'Глибоко під землею, поруч (до 4 блоків) аметистові кристали. Тера-мушля, 10 секунд.'),
   ('zygarde', 'Зайгард', ML + 'zygarde_cube', 'Куб Зайгарда', ['Охоронець екосистем, розсипаний на клітини по всьому світу.'],
    'Збирай клітини й ядра Зайгарда (скрині) у Куб. Коли куб заряджений — у ньому є кнопка «Призвати».'),
 ]),
 ('krai', 'Край', 'minecraft:end_crystal', ['Ті, хто прийшов з порожнечі.'], [
   ('eternatus', 'Етернатус', ML + 'eternatus_core', 'Ядро Етернатуса', ['Космічна сила, від якої покемони ростуть до небес.'],
    'Вимір Краю. Ядро Етернатуса, 10 секунд.'),
   ('necrozma', 'Некрозма', ML + 'necro_prism', 'Некропризма', ['Той, хто пожирає світло.'],
    'Край, низько над безоднею (нижче висоти 45). Некропризма, 10 секунд.'),
 ]),
 ('nezer', 'Незер (згодом)', 'minecraft:netherrack', ['Пекельні легенди. Окремі ритуали — у майбутньому оновленні, поки кличе Кам\'яна баба в Незері.'], [
   ('hoopa', 'Хупа', ML + 'hoopa_ring', 'Кільце Хупи', ['Пустун, що грається порталами.'],
    'Кожен прохід крізь портал у Незер чи з нього — 1% шансу, а з Кільцем Хупи в інвентарі — 10%.'),
   ('moltres', 'Молтрес', 'minecraft:blaze_rod', 'нічого', ['Вогняний птах Незеру.'], 'Поки що: Кам\'яна баба в Незері.'),
   ('chiyu', 'Чі-Ю', 'minecraft:blaze_rod', 'нічого', ['Рибка-руйнівниця з лави.'], 'Поки що: Кам\'яна баба в Незері.'),
 ]),
]
pan = []
for gi, (gk, gname, gicon, gdesc, legends) in enumerate(GROUPS):
    hub = 'pan_' + gk
    pan.append(Q(hub, gname, gdesc + ['', KEYS], [C], [XP(20)], deps=['shiny_info'], x=0, y=gi * 2.5, shape='gear', size=1.5, icon=gicon))
    for li, (sp, ua, key, keyua, lore, how) in enumerate(legends):
        tasks = []
        if key.startswith(ML) or key.startswith('safari:') or sp in ('zapdos', 'articuno'):
            tasks.append(I(key))
        tasks.append(CT('catch', 1, pokemon=[sp]))
        deps = [hub] + (['leg_regirock', 'leg_regice', 'leg_registeel'] if sp == 'regigigas' else []) + (['leg_mew'] if sp == 'mewtwo' else [])
        pan.append(Q('leg_' + sp, ua, lore + ['', 'Ритуал: ' + how, '', 'Ключ: ' + keyua + '.'],
                     tasks, [XP(300 if sp != 'regigigas' else 800), R('cobblemon:rare_candy', 2)], deps=deps,
                     x=2 + li * 1.6, y=gi * 2.5, shape='hexagon', size=1.2, icon=key if key != 'minecraft:blaze_rod' else 'minecraft:magma_cream'))
SHRINES = {
 'nebo': [('cobblemonextrastructures:sky_pillar', 'Небесний стовп', 'Вежа до хмар, де ночує небесний змій.')],
 'voda': [('legendarymonuments:lugia_temple', 'Храм у глибинах', 'Храм, де Лугія ховається від світу.'),
          ('legendarymonuments:southern_island', 'Південний острів', 'Острів, куди прилітають Латіас і Латіос.'),
          ('legendarymonuments:kyuremcave', 'Печера Кюрема', 'Крижана печера порожнього дракона.')],
 'zemlia': [('legendarymonuments:snowpoint_temple', 'Сніговий храм', 'Під ним спить Реджигігас.'),
            ('legendarymonuments:throneroom_of_knightly_heroes', 'Тронна зала героїв', 'Тут чекають меч і щит.')],
 'lis': [('legendarymonuments:tree_of_life', 'Дерево життя', 'Ксернеас спить під його корінням.'),
         ('legendarymonuments:crown_shrine', 'Святилище корони', 'Король урожаю шукає свого коня.')],
 'hlybyny': [('legendarymonuments:final_island', 'Острів у небі', 'Кажуть, Мю там грається серед хмар. Карту шукай у храмах джунглів.')],
 'krai': [('legendarymonuments:eternatus_cocoon', 'Кокон Етернатуса', 'Щось космічне спить у коконі.')],
 'nezer': [('legendarymonuments:hoopa_pyramid', 'Піраміда Хупи', 'Пустун сховав тут свої кільця.')],
}
for gi, (gk, gname, gicon, gdesc, legends) in enumerate(GROUPS):
    for si, (st, sname, sdesc) in enumerate(SHRINES.get(gk, [])):
        pan.append(Q('shr_' + st.split(':')[1], sname, [sdesc, '', 'Святилище з мода Legendary Monuments / Extra Structures. Компас дослідника: шукай ' + st + '.',
                     'Усередині — свій спосіб покликати легенду (п\'єдестал, ключ або випробування).'],
                     [S(st)], [XP(150)], deps=['pan_' + gk], x=2 + (len(legends) + si) * 1.6, y=gi * 2.5, shape='diamond', optional=True, icon='minecraft:compass'))
chapter('panteon', 'Пантеон легенд', 'Ритуали: кожна легенда приходить по-своєму.', 'mythsandlegends:jade_orb', pan)
chapter('lehendy', 'Легенди Хортиці', 'Блискучі покемони, кам\'яні баби і ті, про кого співають кобзарі.', 'safari:kamiana_baba', [
    Q('shiny_info', 'Блискучі', ['Приблизно один покемон на 8 тисяч народжується блискучим — іншого кольору, з іскрами.', '',
      'Коли блискучий з\'являється біля когось із вас:', '• у чаті — оголошення і точка для JourneyMap (натисни — і вона на мапі);',
      '• дзвін кришталю;', '• покемон світиться крізь стіни 2 хвилини.', '', 'Біжи всі разом. Він не чекатиме.'],
      [C], [XP(10)], deps=['dzhura_done'], x=0, y=0, shape='gear', size=1.5),
    Q('zorepad', 'Зорепад', ['Раз на багато ночей (шанс 4%) над степом починається зорепад: до ранку кожен, хто стоїть під відкритим небом, може побачити, як зірка падає блискучим покемоном.', '',
      'Не хочеш чекати долі — запали Зоряну свічку: ПКМ уночі під небом, і три зірки впадуть до тебе (по одній за хвилину).', '',
      'Рецепт дорогий, бо бажання — штука дорога: 4 діамантові блоки, 2 смарагдові, 2 відлунки з древнього міста, кластер аметисту й рідкісна цукерка.'],
      [I('safari:zoriana_svichka')], [XP(200)], deps=['shiny_info'], x=-2, y=-1, optional=True, icon='safari:zoriana_svichka'),
    Q('shiny1', 'Блиск у траві', ['Таємний квест: впіймай блискучого покемона.'],
      [CT('catch', 1, shiny=True)], [XP(300), R('cobblemon:ultra_ball', 8), SAY('хтось упіймав блискучого покемона! Січ у захваті.')],
      deps=['shiny_info'], x=2, y=-1, invisible=True),
    Q('shiny5', 'Колекціонер блиску', ['Таємний квест: п\'ять блискучих.'],
      [CT('catch', 5, shiny=True)], [XP(800), R('cobblemon:master_ball')], deps=['shiny1'], x=4, y=-1, invisible=True),
    Q('baba', 'Кам\'яна баба', ['Степові баби стояли на курганах тисячу років. Кажуть, вони кличуть легенди.', '',
      'Рецепт: різьблена кам\'яна цегла по боках, золотий блок зверху, місячний камінь у центрі, прецизійний механізм унизу.', '',
      'Як працює:', '• Стань у радіусі 6 блоків від баби і не рухайся (AFK) хоча б хвилину.',
      '• Кожні 20 секунд — шанс 2% приманити легендарного покемона (рівень 70); +1% за кожного друга поруч.',
      '• Після появи легенди баба відпочиває 30 хвилин.', '', 'Хто прийде — залежить від місця:',
      'Це запасний шлях. Справжні ритуали кожної легенди — у главі «Пантеон легенд».', '', 'Перевірка: /baba біля баби.'],
      [I('safari:kamiana_baba')], [XP(100)], deps=['shiny_info', 'gym_koga'], x=2, y=1),
    Q('ruina', 'Курган у степу', ['Дуже рідко в степах, на луках і в саванах трапляються руїни з кам\'яною бабою. Вона працює так само, як скрафтована.', '',
      'Перевірити бабу: стань поруч і введи /baba — побачиш пул, відпочинок і свій AFK.'],
      [S('safari:ruina_baby')], [XP(150)], deps=['shiny_info'], x=0, y=2.5, optional=True),
    Q('legend1', 'Легенда в покеболі', ['Впіймай будь-якого легендарного покемона. Майстербол — не сором.'],
      [CT('catch', 1, pokemon=LEGENDS)], [XP(400), R('cobblemon:ultra_ball', 16)], deps=['baba'], x=4, y=1),
    Q('legend5', 'Пантеон', ['П\'ять легенд у ПК. Кобзарі вже складають думу.'],
      [CT('catch', 5, pokemon=LEGENDS)], [XP(1000)], deps=['legend1'], x=6, y=1),
    Q('shiny_legend', 'Золота легенда', ['Таємний квест: блискучий легендарний.'],
      [CT('catch', 1, pokemon=LEGENDS, shiny=True)], [XP(2000), SAY('БЛИСКУЧА ЛЕГЕНДА! Про це співатимуть століттями.')],
      deps=['legend1'], x=6, y=-1, invisible=True),
    Q('pernach', 'Кошовий отаман', ['Ліга підкорена, фабрика гуде, легенди в ПК, степ обійдено.', '', 'Рада одноголосно обирає тебе кошовим отаманом. Тримай пернач.'],
      [C], [XP(1000), R('safari:pernach'), SAY('обрано нового кошового отамана! Слава і Пернач!')],
      deps=['champion', 'f_done', 'legend1', 'mandrivnyk'], x=8, y=0, shape='diamond', size=2.0),
])


# 7. Мега-таємниця (прихована, відкривається натяками)
MS = 'mega_showdown:mega_showdown/'
mega = [
    Q('m_start', 'Мега-таємниця', ['Ти знайшов ключ-камінь. Тепер ти бачиш те, чого не бачать інші: покемони можуть ставати сильнішими просто в бою.', '',
      'Чотири шляхи: мега-еволюція, Z-кристали, динамакс і терасталізація. Можна йти будь-яким.'],
      [C], [XP(100)], deps=['hint_step', 'hint_liga'], x=0, y=0, shape='gear', size=1.5, any_dep=True),
    Q('m_struct', 'Скарбниця мега-каменів', ['Мега-камені лежать у спеціальних спорудах. Компас дослідника знайде їх (шукай споруди mega_showdown).'],
      [A(MS + 'mega/find_mega_structure')], [XP(80)], deps=['m_start'], x=2, y=-2),
    Q('m_stone', 'Мега-камінь', ['Знайди будь-який мега-камінь — для конкретного покемона (Чарізардит, Генгарит…).'],
      [A(MS + 'mega/get_any_mega_stone')], [XP(80)], deps=['m_struct'], x=4, y=-2),
    Q('m_bracelet', 'Мега-браслет', ['Ключ-камінь у браслеті — і ти можеш активувати мега-еволюцію в бою. Рецепт браслета — у JEI.'],
      [A(MS + 'mega/get_any_mega_bracelet')], [XP(80)], deps=['m_start'], x=2, y=-3.5),
    Q('m_evolve', 'Мега-еволюція!', ['Дай покемону його мега-камінь, вдягни браслет і в бою натисни мега-кнопку.'],
      [A(MS + 'mega/mega_evolve')], [XP(300), R('cobblemon:rare_candy', 2)], deps=['m_stone', 'm_bracelet'], x=6, y=-2.5, shape='gear', size=1.25),
    Q('z_struct', 'Руїни Z-сили', ['Стародавні руїни, де ховаються Z-кристали. Компас дослідника — у поміч.'],
      [A(MS + 'z/find_z_structure')], [XP(80)], deps=['m_start'], x=2, y=-0.5),
    Q('z_ring', 'Z-кільце', ['Z-кільце дозволяє раз за бій вивільнити Z-прийом.'],
      [A(MS + 'z/get_z_ring')], [XP(80)], deps=['z_struct'], x=4, y=-0.5),
    Q('z_move', 'Z-прийом', ['Дай покемону Z-кристал його типу і проведи Z-прийом у бою.'],
      [A(MS + 'z/z_moves')], [XP(300)], deps=['z_ring'], x=6, y=-0.5, shape='gear', size=1.25),
    Q('d_struct', 'Казковий ліс динамаксу', ['Динамакс-енергія б\'є з-під землі в особливих місцях. Знайди казковий ліс.'],
      [A(MS + 'dynamax/find_dynamax_structure')], [XP(80)], deps=['m_start'], x=2, y=1),
    Q('d_band', 'Динамакс-пов\'язка', ['Без пов\'язки динамакс неможливий. Рецепт — у JEI.'],
      [A(MS + 'dynamax/get_dynamax_band')], [XP(80)], deps=['d_struct'], x=4, y=1),
    Q('d_max', 'Козак-велетень', ['Динамаксуй покемона в бою — він виросте до розмірів Запорізької вежі.'],
      [A(MS + 'dynamax/dynamax')], [XP(300)], deps=['d_band'], x=6, y=1, shape='gear', size=1.25),
    Q('t_orb', 'Тера-сфера', ['Тера-сфера змінює тип покемона просто в бою. Створи її (рецепт у JEI).'],
      [A(MS + 'tera/get_tera_orb')], [XP(80)], deps=['m_start'], x=2, y=2.5),
    Q('t_tera', 'Терасталізація', ['Терасталізуй покемона в бою — він засяє кристалом.'],
      [A(MS + 'tera/terastallized')], [XP(300)], deps=['t_orb'], x=4, y=2.5, shape='gear', size=1.25),
    Q('m_all', 'Більше фокусів, ніж у цирку', ['Таємний квест: спробуй усі чотири силові прийоми.'],
      [A(MS + 'hidden/all_gimmick')], [XP(1000), R('safari:kleinod_pechatka')], deps=['m_evolve', 'z_move', 'd_max', 't_tera'], x=8, y=0, invisible=True),
]
chapter('mega', 'Мега-таємниця', 'Ключ-камінь, Z-кристали, динамакс і тера. Для тих, хто знайшов камінь, що світиться.', 'mega_showdown:keystone', mega)

# 8. Іві та родина
EEV = [('vaporeon', 'Вапореон', 'водяний камінь'), ('jolteon', 'Джолтеон', 'громовий камінь'), ('flareon', 'Флареон', 'вогняний камінь'),
       ('leafeon', 'Ліфеон', 'листяний камінь'), ('glaceon', 'Гласеон', 'крижаний камінь'),
       ('espeon', 'Еспеон', 'висока дружба вдень (гуляй, годуй, лікуй, не давай знепритомніти)'),
       ('umbreon', 'Амбреон', 'висока дружба вночі'),
       ('sylveon', 'Сільвеон', 'висока дружба + Іві знає прийом типу «фея»')]
ivi = [Q('eevee', 'Іві', ['Іві — покемон, що може стати вісьмома різними. Найчастіше трапляється на рівнинах і в лісах, поруч із селами.', '',
         'Впіймай кількох Іві: щоб зібрати всю родину, знадобиться вісім.'],
         [CT('catch', 1, pokemon=['eevee'])], [XP(40), R('cobblemon:poke_ball', 8)], deps=['dzhura_done'], x=0, y=0, shape='gear', size=1.5)]
for n, (sp, ua, how) in enumerate(EEV):
    ivi.append(Q('ev_' + sp, ua, [f'Як отримати: {how}.', '', 'Квест відстежує саме еволюцію в цього покемона.'],
                 [CT('evolve_into', 1, pokemon=[sp])], [XP(80)], deps=['eevee'], x=2 + (n % 4) * 2, y=-1.5 if n < 4 else 1.5))
ivi.append(Q('ev_all', 'Уся родина в зборі', ['Вісім іволюцій у твоєму ПК. Можна відкривати фотостудію.'],
             [C], [XP(500), R('cobblemon:shiny_stone', 2), SAY('хтось зібрав усіх іволюцій! Іві-клуб Хортиці вітає.')],
             deps=['ev_' + e[0] for e in EEV], x=10, y=0, shape='gear', size=1.5))
chapter('ivi', 'Іві та родина', 'Вісім доріг одного покемона. Збери їх усі.', 'cobblemon:shiny_stone', ivi)

# 9. Яйця й кістки
yk = [
    Q('pasture', 'Пасовище', ['Пасовище: дошки, ПК і лійка. Випусти туди двох покемонів однієї групи яєць — і з часом з\'явиться яйце.', '',
      'Яйце забирається з самого блоку пасовища. Ношене в інвентарі — вилуплюється саме.'],
      [A('cobblemon:catching/use_pasture')], [XP(40)], deps=['dzhura_done'], x=0, y=0, shape='gear', size=1.5),
    Q('egg', 'Перше яйце', ['Тисни галочку, коли знайдеш перше яйце в пасовищі. Покемони з яєць знають «яєчні» прийоми батьків.'],
      [C], [XP(40)], deps=['pasture'], x=2, y=-1),
    Q('incubator', 'Інкубатор', ['Інкубатор висиджує яйця в рази швидше за кишеню. У нас його рецепт — із латуні Create, і відкривається він лише від обертання поруч.', '',
      'Рецепт: скло зверху, латунний лист — тюк сіна — латунний лист, латунний корпус — прецизійний механізм — латунний корпус.'],
      [I('cobblemon_incubator:egg_incubator')], [XP(100)], deps=['egg', 'f_line'], x=4, y=-1),
    Q('scanner', 'Сканер розведення', ['Сканер (ПКМ по пасовищу) показує, які яйця можуть з\'явитися. Знадобиться, щоб вивести блискучого чи з потрібною природою.'],
      [I('cobblemon_incubator:breeding_scanner')], [XP(60)], deps=['incubator'], x=6, y=-1, optional=True),
    Q('fossil', 'Скам\'янілість', ['Скам\'янілості лежать у пісковику, глині, під водою й у руїнах. А ще: кістяний блок під дробильними колесами Create дає кістне борошно і ~2% шансу на кожну скам\'янілість.'],
      [A('cobblemon:geological/obtain_fossil')], [XP(60)], deps=['pasture'], x=2, y=1),
    Q('analyzer', 'Аналізатор', ['Аналізатор скам\'янілостей + резервуар відновлення (два блоки поверх) оживляють скам\'янілість. Обидва працюють лише від обертання Create впритул.'],
      [I('cobblemon:fossil_analyzer'), I('cobblemon:restoration_tank')], [XP(80)], deps=['fossil'], x=4, y=1),
    Q('jurassic', 'Юрський період на Хортиці', ['Оживи першого стародавнього покемона.'],
      [A('cobblemon:geological/resurrect_pokemon')], [XP(200)], deps=['analyzer'], x=6, y=1, shape='gear', size=1.25),
]
chapter('yaitsia_i_kistky', 'Яйця й кістки', 'Розведення, інкубатори і скам\'янілості — на обертанні Create.', 'cobblemon:fossil_analyzer', yk)

# ── запис ───────────────────────────────────────────────
def task_obj(t, key=None):
    d = {'id': sid('t', *key) if key else nid()}
    if t[0] == 'item':
        d.update(type='item', item={'count': Raw('1'), 'id': t[1]})
        if t[2] > 1: d['count'] = Raw(f'{t[2]}L')
        if not item_ok(t[1]): problems.append('предмет ' + t[1])
    elif t[0] == 'biome': d.update(type='biome', biome=t[1])
    elif t[0] == 'structure':
        d.update(type='structure', structure=t[1])
        if not (t[1].startswith(('minecraft:', '#minecraft:', '#safari:')) or t[1] in STRUCTS): problems.append('споруда ' + t[1])
    elif t[0] == 'advancement':
        d.update(type='advancement', advancement=t[1], criterion='')
        if t[1] not in ADVS: problems.append('ачівка ' + t[1])
    elif t[0] == 'check': d.update(type='checkmark')
    elif t[0] == 'cobblemon':
        c = t[1]
        d.update(type='cobblemon_tasks:cobblemon_task', action=c['action'], amount=Raw(f"{c['amount']}L"), biome=c['biome'], dimension='',
                 form='', gender='', poke_ball_used='', pokemon=c['pokemon'], pokemon_type=c['pokemon_type'], region='', natures='',
                 dex_progress=c['dex'], min_level=Raw('0'), max_level=Raw('0'),
                 shiny=Raw('true' if c['shiny'] else 'false'), time_min=Raw(f"{c['tmin']}L"), time_max=Raw(f"{c['tmax']}L"))
        if ',' in c['pokemon'] or not c['pokemon']: d['icon'] = {'count': Raw('1'), 'id': 'cobblemon:master_ball' if ',' in c['pokemon'] else 'cobblemon:poke_ball'}
    return d


def reward_obj(r, key=None):
    rid = sid('r', *key) if key else nid()
    if r[0] == 'xp': return {'id': rid, 'type': 'xp', 'xp': Raw(str(r[1]))}
    if r[0] == 'ritem':
        if not item_ok(r[1]): problems.append('нагорода ' + r[1])
        return {'id': rid, 'type': 'item', 'item': {'count': Raw(str(r[2])), 'id': r[1]}}
    if r[0] == 'cmd': return {'id': rid, 'type': 'command', 'command': r[1], 'elevate_perms': Raw('true'), 'silent': Raw('true'), 'auto': 'invisible'}


ORDER = ['pershyi_den', 'shchodennyk', 'step_i_plavni', 'ivi', 'kozatska_kukhnia', 'yaitsia_i_kistky', 'andezytova_doba',
         'shliakh_do_lihy', 'kreslennia', 'pokebolna_fabryka', 'skarbnytsia', 'ukrzaliznytsia', 'mandry', 'lehendy',
         'svyatyni', 'svii_dtek', 'panteon', 'lehendarni_pamiatky', 'pekelne_vidriadzhennia', 'mega']
chapters = {}
for ch in CH:
    qs = []
    for q in ch['quests']:
        d = {'id': K[q['k']], 'x': Raw(f"{float(q['x'])}d"), 'y': Raw(f"{float(q['y'])}d"), 'tasks': [task_obj(t, (q['k'], str(i))) for i, t in enumerate(q['tasks'])]}
        if q['deps']:
            for dk in q['deps']:
                if dk not in K: problems.append(f'залежність {dk} у {q["k"]}')
            d['dependencies'] = [K[dk] for dk in q['deps'] if dk in K]
        if q['rewards']: d['rewards'] = [reward_obj(r, (q['k'], str(i))) for i, r in enumerate(q['rewards'])]
        if q['shape']: d['shape'] = q['shape']
        if q['size']: d['size'] = Raw(f"{q['size']}d")
        if q['optional']: d['optional'] = Raw('true')
        if q['invisible']: d['invisible'] = Raw('true')
        if q['any_dep']: d['dependency_requirement'] = 'one_completed'
        if q['icon']:
            d['icon'] = {'count': Raw('1'), 'id': q['icon']}
            for t in d['tasks']:
                if t.get('type') == 'cobblemon_tasks:cobblemon_task': t['icon'] = {'count': Raw('1'), 'id': q['icon']}
        qs.append(d)
        if q['title']: lang[f'quest.{d["id"]}.title'] = q['title']
        if q['desc']: lang[f'quest.{d["id"]}.quest_desc'] = q['desc']
    chapters[ch['fn']] = {'default_hide_dependency_lines': Raw('false'), 'default_quest_shape': '', 'filename': ch['fn'], 'group': '',
                          'icon': {'count': Raw('1'), 'id': ch['icon']}, 'id': ch['id'], 'quest_links': [], 'quests': qs}
    lang[f'chapter.{ch["id"]}.title'] = ch['title']
    lang[f'chapter.{ch["id"]}.chapter_subtitle'] = [ch['subtitle']]
for fn, ch, ids in ported:
    ch['group'] = ''
    chapters[fn] = ch

os.makedirs(f'{OUT}/chapters', exist_ok=True); os.makedirs(f'{OUT}/lang', exist_ok=True)
for f in os.listdir(f'{OUT}/chapters'): os.remove(f'{OUT}/chapters/{f}')
for i, fn in enumerate(ORDER):
    ch = chapters[fn]
    ch['order_index'] = Raw(str(i))
    ch['hide_quest_until_deps_complete'] = Raw('true' if fn == 'mega' else 'false')
    if fn == 'panteon': ch['default_hide_dependency_lines'] = Raw('true')
    open(f'{OUT}/chapters/{fn}.snbt', 'w', encoding='utf-8', newline='\n').write(snbt.dump(ch) + '\n')

data = snbt.parse(open(f'{DQ}/data.snbt', encoding='utf-8').read())
data['id'] = nid() if not re.fullmatch(r'[0-7][0-9A-F]{15}', str(data.get('id', ''))) else data['id']
lang[f'file.{data["id"]}.title'] = 'Запорізьке сафарі v0.6'
open(f'{OUT}/data.snbt', 'w', encoding='utf-8', newline='\n').write(snbt.dump(data) + '\n')
open(f'{OUT}/chapter_groups.snbt', 'w', encoding='utf-8', newline='\n').write('{\n\tchapter_groups: [ ]\n}\n')
txt = snbt.dump(lang) + '\n'
for k, v in list(lang.items()):
    lang[k] = [x.replace(' & ', ' і ') for x in v] if isinstance(v, list) else v.replace(' & ', ' і ')
for l in ('uk_ua', 'en_us'):
    open(f'{OUT}/lang/{l}.snbt', 'w', encoding='utf-8', newline='\n').write(txt)

# перевірки: усі ID валідні й унікальні, залежності існують
alltxt = ''.join(open(f'{OUT}/chapters/{f}', encoding='utf-8').read() for f in os.listdir(f'{OUT}/chapters'))
ids = re.findall(r'\bid: "([0-9A-F]{16})"', alltxt)
bad = [i for i in ids if i[0] not in '01234567']
dup = {i for i in ids if ids.count(i) > 1}
qids = set(re.findall(r'\n\t\t\{\n(?:\t\t\t.*\n)*?\t\t\tid: "([0-9A-F]{16})"', alltxt))
deps = set(re.findall(r'^\t\t\t\t"([0-9A-F]{16})"$', alltxt, re.M))
print('розділів', len(ORDER), 'ID', len(ids), 'погані', bad[:5], 'дублікати', list(dup)[:5], 'висячі залежності', list(deps - set(ids))[:5])
print('\n'.join(problems) or 'проблем нема')
