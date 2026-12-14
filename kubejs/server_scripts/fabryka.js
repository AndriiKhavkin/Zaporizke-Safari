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
  'cobblemon:restoration_tank': 'Резервуар відновлення'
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
Object.keys(SAFARI_POWERED).forEach(id => {
  BlockEvents.rightClicked(id, event => {
    if (String(event.hand) != 'MAIN_HAND') return
    if (safariSpinning(event.block)) return
    event.player.setStatusMessage(Text.of('§c⚙ ' + SAFARI_POWERED[id] + ' без струму: §7постав впритул вал або шестерню Create, що крутиться'))
    event.cancel()
  })
})
