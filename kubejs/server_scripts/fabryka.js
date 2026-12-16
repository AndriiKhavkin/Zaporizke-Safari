// Create × Cobblemon: кращі покеболи тільки з фабрики, машини Cobblemon працюють лише від обертання Create.
// Повний ланцюжок покеболів дає мод Create: Cobblemon Integrations — тут ми лише прибираємо «обхідні» рецепти.
ServerEvents.recipes(event => {
  // Великий покебол — лише з фабрики: верх із листа синіх абрикорнів + армований низ (див. «Покебольна фабрика»)
  event.remove({ id: 'cobblemon:great_ball' })
  // Ультрабол — на верстаті, але серце кулі (вдосконалений низ) робиться лише на Create із золотого листа
  event.remove({ id: 'cobblemon:ultra_ball' })
  event.shaped('4x cobblemon:ultra_ball', [' t ', 'lcr', ' b '], {
    t: 'cobblemon:black_apricorn', l: 'cobblemon:yellow_apricorn', r: 'cobblemon:yellow_apricorn', b: 'cobblemon:black_apricorn',
    c: 'createcobblemonintegrations:advanced_ball_bottom'
  })
  // Паростки абрикорнів: абрикорн + кісткове борошно на верстаті, або млин Create (повільніше, але з бонусом).
  // Дикі дерева теж дають паростки, коли збираєш з них плоди (ПКМ) — але рідко.
  ;['red', 'yellow', 'green', 'blue', 'pink', 'black', 'white'].forEach(c => {
    event.shapeless('cobblemon:' + c + '_apricorn_seed', ['cobblemon:' + c + '_apricorn', 'minecraft:bone_meal']).id('safari:parostok_' + c)
    event.custom({
      type: 'create:milling', processing_time: 100,
      ingredients: [{ item: 'cobblemon:' + c + '_apricorn' }],
      results: [{ id: 'cobblemon:' + c + '_apricorn_seed' }, { id: 'cobblemon:' + c + '_apricorn_seed', chance: 0.25 }]
    }).id('safari:mlyn_parostok_' + c)
  })
  // Лікувальна машина: замість Максимального відродження — андезитова механіка
  event.remove({ id: 'cobblemon:healing_machine' })
  event.shaped('cobblemon:healing_machine', ['CCC', 'AGA', 'ARA'], {
    C: 'create:copper_sheet', A: 'create:andesite_casing', G: 'create:cogwheel', R: 'minecraft:redstone'
  })
  // Фабрична цукерка: досвід з Create + цукор + рідкісна цукерка ← для запеклих
  event.custom({
    type: 'create:mixing', heat_requirement: 'superheated',
    ingredients: [{ item: 'cobblemon:exp_candy_l' }, { item: 'cobblemon:exp_candy_l' }, { item: 'minecraft:golden_apple' }],
    results: [{ id: 'cobblemon:rare_candy' }]
  })
  // Скам'янілості: кістяний блок під дробильними колесами
  event.custom({
    type: 'create:crushing', processing_time: 300,
    ingredients: [{ item: 'minecraft:bone_block' }],
    results: [{ id: 'minecraft:bone_meal', count: 6 },
      { id: 'cobblemon:helix_fossil', chance: 0.02 }, { id: 'cobblemon:dome_fossil', chance: 0.02 },
      { id: 'cobblemon:old_amber_fossil', chance: 0.015 }, { id: 'cobblemon:root_fossil', chance: 0.02 },
      { id: 'cobblemon:claw_fossil', chance: 0.02 }, { id: 'cobblemon:skull_fossil', chance: 0.02 },
      { id: 'cobblemon:armor_fossil', chance: 0.02 }, { id: 'cobblemon:cover_fossil', chance: 0.02 },
      { id: 'cobblemon:plume_fossil', chance: 0.02 }, { id: 'cobblemon:jaw_fossil', chance: 0.02 },
      { id: 'cobblemon:sail_fossil', chance: 0.02 }]
  })
  // Інкубатор — з деталей Create (оригінальний рецепт прибрано)
  event.remove({ output: 'cobblemon_incubator:egg_incubator' })
  event.shaped('cobblemon_incubator:egg_incubator', ['GGG', 'BHB', 'CPC'], {
    G: 'minecraft:glass', B: 'create:brass_sheet', H: 'minecraft:hay_block', C: 'create:brass_casing', P: 'create:precision_mechanism'
  })
  // Наша кухня на Create: тараня в коптильному вентиляторі вже працює (вентилятор крізь вогонь = копчення)
  event.custom({
    type: 'create:mixing', heat_requirement: 'heated',
    ingredients: [{ item: 'minecraft:wheat' }, { item: 'minecraft:porkchop' }, { item: 'minecraft:carrot' }, { item: 'minecraft:baked_potato' }],
    results: [{ id: 'safari:kulish' }]
  })
})

// Машини Cobblemon, яким потрібне обертання поруч
const SAFARI_POWERED = {
  'cobblemon:healing_machine': 'Лікувальна машина',
  'cobblemon:fossil_analyzer': 'Аналізатор скам\'янілостей',
  'cobblemon:restoration_tank': 'Резервуар відновлення',
  'cobblemon_incubator:egg_incubator': 'Інкубатор',
  'cobblemon_incubator:gene_fusion': 'Машина злиття генів'
}
function safariSpinning(block) {
  const dirs = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]
  for (let i = 0; i < dirs.length; i++) {
    let be = block.offset(dirs[i][0], dirs[i][1], dirs[i][2]).entity
    if (!be) continue
    try {
      if (be.getSpeed && Math.abs(be.getSpeed()) > 0) return true
    } catch (e) { }
  }
  return false
}
// Обертання потрібне лише машинам, які поставив гравець. Згенеровані (покецентри, медпункти, курені) працюють самі.
function safariMachineKey(block) { return 'safari_m_' + String(block.dimension) + '|' + block.x + ',' + block.y + ',' + block.z }
Object.keys(SAFARI_POWERED).forEach(id => {
  BlockEvents.placed(id, event => { event.block.level.server.persistentData.putBoolean(safariMachineKey(event.block), true) })
  BlockEvents.broken(id, event => { event.block.level.server.persistentData.remove(safariMachineKey(event.block)) })
  BlockEvents.rightClicked(id, event => {
    if (String(event.hand) != 'MAIN_HAND') return
    let srv = event.block.level.server
    if (!srv.persistentData.getBoolean(safariMachineKey(event.block))) return
    if (safariSpinning(event.block)) {
      // відключення ДТЕК: машина стоїть, якщо в гравця нема власного генератора (див. dtek.js)
      if (srv.persistentData.getLong('safari_blackout_until') > event.block.level.getTime() && !event.player.getTags().contains('safari.energy')) {
        event.player.setStatusMessage(Text.of('§e⚡ ДТЕК: §7у твоєму районі відключення. Постав власний генератор (Стірлінг чи дизель) — і світло буде.'))
        event.cancel()
      }
      return
    }
    event.player.setStatusMessage(Text.of('§c⚙ ' + SAFARI_POWERED[id] + ' без струму: §7постав впритул вал або шестерню Create, що крутиться'))
    event.cancel()
  })
})
