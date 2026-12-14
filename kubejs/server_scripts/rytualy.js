// Ритуали легенд. Тримай ключовий предмет у руці там, де велить лор, кілька секунд — і легенда прийде.
// Місце/погода/час перевіряються предикатами safari:rytual/<вид>; решта — тут.
// Ключові предмети (крім блакитного льоду й зразка ДНК) не витрачаються, але ритуал має відпочинок 60 хв на гравця.
// /rytual — що з умов виконано для предмета в руці.
const SAFARI_RYT = [
  // вид, предмет у руці, секунд утримувати, додаткова перевірка, повідомлення
  { sp: 'rayquaza', ua: 'Рейкваза', item: 'mythsandlegends:jade_orb', hold: 5, extra: p => p.onGround(), why: 'стоїш на землі в хмарах (висота 192+)', msg: 'Хмари розступилися — з неба спускається Рейкваза!' },
  { sp: 'thundurus', ua: 'Тандурус', item: 'mythsandlegends:reveal_glass', hold: 10, why: 'гроза, висота 120+, відкрите небо', msg: 'Грім відповів Дзеркалу правди — це Тандурус!' },
  { sp: 'tornadus', ua: 'Торнадус', item: 'mythsandlegends:reveal_glass', hold: 5, extra: p => p.isFallFlying(), why: 'дощ і політ на елітрах', msg: 'Вихор підхопив тебе в небі — це Торнадус!' },
  { sp: 'landorus', ua: 'Ландорус', item: 'mythsandlegends:reveal_glass', hold: 10, why: 'бедленд на світанку', msg: 'Червона земля здригнулась — прийшов Ландорус!' },
  { sp: 'enamorus', ua: 'Енаморус', item: 'mythsandlegends:reveal_glass', hold: 10, why: 'вишневий гай уночі повного місяця', msg: 'Пелюстки закружляли під повним місяцем — це Енаморус!' },
  { sp: 'regieleki', ua: 'Реджиелекі', item: 'mythsandlegends:plasma_tablet', hold: 10, why: 'гроза біля руїн метеоритного поля бою', msg: 'Табличка спалахнула плазмою — прокинувся Реджиелекі!' },
  { sp: 'lugia', ua: 'Лугія', item: 'mythsandlegends:silver_wing', hold: 10, why: 'крижані вершини вночі', msg: 'Срібне крило засяяло над льодом — з хмар спускається Лугія!' },
  { sp: 'kyogre', ua: 'Кайогр', item: 'mythsandlegends:blue_orb', hold: 10, why: 'стоїш у воді в підземній затопленій печері (нижче 40)', msg: 'Підземне озеро закипіло — з глибини піднімається Кайогр!' },
  { sp: 'articuno', ua: 'Артікуно', item: 'minecraft:blue_ice', hold: 10, consume: true, why: 'снігопад біля крижаного вівтаря (руїни)', msg: 'Блакитний лід розсипався інеєм — прилетів Артікуно!' },
  { sp: 'regice', ua: 'Реджайс', item: 'mythsandlegends:ice_tablet', hold: 10, why: 'всередині іглу', msg: 'Іглу вкрилося візерунками Брайля — прокинувся Реджайс!' },
  { sp: 'kyurem', ua: 'Кюрем', item: 'mythsandlegends:dna_splicer', hold: 10, why: 'крижані шпилі вночі', msg: 'Мороз скував усе довкола — прийшов Кюрем!' },
  { sp: 'latias', ua: 'Латіас', item: 'mythsandlegends:eon_ticket', hold: 10, why: 'пляж на заході сонця', msg: 'На хвилях блиснуло червоне — це Латіас!' },
  { sp: 'latios', ua: 'Латіос', item: 'mythsandlegends:eon_ticket', hold: 10, why: 'пляж уночі повного місяця', msg: 'Під повним місяцем над морем пронеслося синє — це Латіос!' },
  { sp: 'regirock', ua: 'Реджирок', item: 'mythsandlegends:stone_tablet', hold: 10, why: 'пустельна піраміда або руїни під пекучим сонцем', msg: 'Пісок посипався з каміння — прокинувся Реджирок!' },
  { sp: 'registeel', ua: 'Реджистіл', item: 'mythsandlegends:steel_tablet', hold: 10, why: 'затоплена кузня (руїни)', msg: 'Ковадла задзвеніли самі — прокинувся Реджистіл!' },
  { sp: 'regidrago', ua: 'Реджидраго', item: 'mythsandlegends:scaly_tablet', hold: 10, why: 'руїни повалених колон', msg: 'Колони заворушилися драконячою лускою — прокинувся Реджидраго!' },
  { sp: 'regigigas', ua: 'Реджигігас', item: 'mythsandlegends:ancient_tablet', hold: 15, why: 'стародавній поміст (руїни)', msg: 'Земля здригнулася від кроків велетня — Реджигігас прокинувся!' },
  { sp: 'zacian', ua: 'Зашіан', item: 'mythsandlegends:rusted_sword', hold: 10, why: 'випробувальні камери', msg: 'Іржа осипалася з меча — прийшов Зашіан!' },
  { sp: 'zamazenta', ua: 'Замазента', item: 'mythsandlegends:rusted_shield', hold: 10, why: 'випробувальні камери', msg: 'Щит загудів — прийшла Замазента!' },
  { sp: 'kubfu', ua: 'Кубфу', item: 'mythsandlegends:kubfus_band', hold: 10, why: 'закинуте село (руїни центру чи хат)', msg: 'У порожньому селі хтось тренується — це Кубфу!' },
  { sp: 'xerneas', ua: 'Ксернеас', item: 'mythsandlegends:sapling_of_life', hold: 10, why: 'старий сад (руїни) або квітковий ліс на світанку', msg: 'Саджанець розцвів веселкою — прокинувся Ксернеас!' },
  { sp: 'zarude', ua: 'Заруд', item: 'mythsandlegends:zarudes_cape', hold: 10, why: 'джунглі вночі', msg: 'Ліани зашелестіли — з хащ виходить Заруд!' },
  { sp: 'calyrex', ua: 'Калірекс', item: 'mythsandlegends:reins_of_unity', hold: 10, why: 'засніжена тайга, гай чи сніжна рівнина', msg: 'Сніг заблищав, наче корона — прийшов Калірекс!' },
  { sp: 'hooh', ua: 'Хо-Ох', item: 'mythsandlegends:rainbow_wing', hold: 5, extra: (p, s) => Date.now() - s.lastRainEnd < 180000, why: 'світанок, щойно скінчився дощ (до 3 хв), відкрите небо', msg: 'Над обрієм спалахнула веселка — летить Хо-Ох!' },
  { sp: 'mew', ua: 'Мю', item: 'mythsandlegends:dr_fujis_diary', hold: 15, why: 'підземна фортеця (стронгхолд)', msg: 'Сторінки щоденника зашелестіли самі — у темряві хихикнув Мю!' },
  { sp: 'terapagos', ua: 'Терапагос', item: 'mythsandlegends:prismatic_shell', hold: 10, extra: (p, s) => safariRytNear(p, 'minecraft:amethyst_cluster', 4), why: 'аметистові кристали поруч, глибоко під землею', msg: 'Кристали заспівали — з-під землі виходить Терапагос!' },
  { sp: 'eternatus', ua: 'Етернатус', item: 'mythsandlegends:eternatus_core', hold: 10, why: 'вимір Краю', msg: 'Небо Краю почервоніло — Етернатус прокинувся!' },
  { sp: 'necrozma', ua: 'Некрозма', item: 'mythsandlegends:necro_prism', hold: 10, why: 'Край, низько над безоднею (нижче 45)', msg: 'Світло згасло довкола — з порожнечі виринає Некрозма!' }
]
const SAFARI_RYT_CD = 60 * 60 * 1000
const SAFARI_RYT_LEVEL = 70
let safariRytState = { lastRainEnd: 0, wasRaining: false, hold: {}, dims: {} }
let safariRytT = 0

function safariRytNear(p, blockId, r) {
  let x0 = Math.floor(p.x), y0 = Math.floor(p.y), z0 = Math.floor(p.z)
  for (let dx = -r; dx <= r; dx++) for (let dy = -r; dy <= r; dy++) for (let dz = -r; dz <= r; dz++)
    if (String(p.level.getBlock(x0 + dx, y0 + dy, z0 + dz).id) == blockId) return true
  return false
}
function safariRytDim(level) {
  let d = level.dimension
  try { if (typeof d == 'function') d = level.dimension() } catch (e) { }
  try { if (d.location) d = d.location() } catch (e) { }
  return String(d)
}
function safariRytPred(server, p, sp) {
  return server.runCommandSilent('execute as ' + p.uuid + ' at @s if predicate safari:rytual/' + sp) > 0
}
function safariRytHas(server, p, item) {
  return server.runCommandSilent('execute as ' + p.uuid + ' if entity @s[nbt={Inventory:[{id:"' + item + '"}]}]') > 0
}
function safariRytSpawn(server, p, sp, msg, dx, dz) {
  let dim = safariRytDim(p.level)
  let x = Math.floor(p.x) + (dx || 3), y = Math.floor(p.y), z = Math.floor(p.z) + (dz || 3)
  let ok = server.runCommandSilent('execute in ' + dim + ' run pokespawnat ' + x + ' ' + y + ' ' + z + ' ' + sp + ' level=' + SAFARI_RYT_LEVEL)
  if (!ok) ok = server.runCommandSilent('execute in ' + dim + ' run spawnpokemonat ' + x + ' ' + y + ' ' + z + ' ' + sp + ' level=' + SAFARI_RYT_LEVEL)
  if (!ok) { console.warn('[safari] ритуал: не вдалося викликати ' + sp); return false }
  server.runCommandSilent('execute in ' + dim + ' run particle minecraft:end_rod ' + x + ' ' + (y + 1) + ' ' + z + ' 1 2 1 0.05 150 force')
  server.runCommandSilent('execute in ' + dim + ' run playsound minecraft:block.beacon.activate master @a ' + x + ' ' + y + ' ' + z + ' 2 0.7')
  server.tell(Text.of('§d§l✦ ' + msg + ' §r§7(' + p.username + ')'))
  server.tell(Text.of('§7   [name:"' + sp + '", x:' + x + ', y:' + y + ', z:' + z + ', dim:' + dim + ']'))
  console.info('[safari] ритуал ' + sp + ' виконав ' + p.username)
  return true
}
function safariRytCooldownLeft(p, sp) {
  return SAFARI_RYT_CD - (Date.now() - p.persistentData.getLong('safari_ryt_' + sp))
}

ServerEvents.tick(event => {
  if (++safariRytT % 20 != 0) return
  let server = event.server
  let ow = server.getLevel('minecraft:overworld')
  let raining = ow.isRaining()
  if (safariRytState.wasRaining && !raining) safariRytState.lastRainEnd = Date.now()
  safariRytState.wasRaining = raining
  server.getPlayerList().getPlayers().forEach(p => {
    if (p.isSpectator()) return
    let key = String(p.uuid)
    // Хупа: прохід крізь портал у Незер чи з нього
    let dim = safariRytDim(p.level), prev = safariRytState.dims[key]
    safariRytState.dims[key] = dim
    if (prev && prev != dim && (prev.indexOf('nether') >= 0 || dim.indexOf('nether') >= 0) && safariRytCooldownLeft(p, 'hoopa') <= 0) {
      let chance = safariRytHas(server, p, 'mythsandlegends:hoopa_ring') ? 0.10 : 0.01
      if (Math.random() < chance && safariRytSpawn(server, p, 'hoopa', 'Портал заіскрив кільцями — з нього визирнув Хупа!', 4, 0))
        p.persistentData.putLong('safari_ryt_hoopa', Date.now())
    }
    let hand = String(p.mainHandItem.id)
    SAFARI_RYT.forEach(r => {
      let hk = key + '|' + r.sp
      if (hand != r.item) { delete safariRytState.hold[hk]; return }
      if (safariRytCooldownLeft(p, r.sp) > 0) return
      let ok = safariRytPred(server, p, r.sp) && (!r.extra || r.extra(p, safariRytState))
      if (!ok) { delete safariRytState.hold[hk]; return }
      let t = (safariRytState.hold[hk] || 0) + 1
      safariRytState.hold[hk] = t
      p.setStatusMessage(Text.of('§d✦ Ритуал: ' + r.ua + ' §7' + t + '/' + r.hold + ' с'))
      if (t < r.hold) return
      delete safariRytState.hold[hk]
      if (safariRytSpawn(server, p, r.sp, r.msg)) {
        p.persistentData.putLong('safari_ryt_' + r.sp, Date.now())
        if (r.consume) server.runCommandSilent('clear ' + p.username + ' ' + r.item + ' 1')
      }
    })
  })
})

// Запдос: блискавка влучила в мідний громовідвід, а поруч тренер із тризубом
EntityEvents.spawned('minecraft:lightning_bolt', event => {
  let e = event.entity, level = e.level, server = level.server
  let x0 = Math.floor(e.x), y0 = Math.floor(e.y), z0 = Math.floor(e.z)
  let rod = false
  for (let dx = -2; dx <= 2 && !rod; dx++) for (let dy = -3; dy <= 2 && !rod; dy++) for (let dz = -2; dz <= 2 && !rod; dz++)
    if (String(level.getBlock(x0 + dx, y0 + dy, z0 + dz).id).indexOf('lightning_rod') >= 0) rod = true
  if (!rod) return
  level.getPlayers().forEach(p => {
    if (p.distanceTo(e) > 32 || safariRytCooldownLeft(p, 'zapdos') > 0) return
    if (!safariRytHas(server, p, 'minecraft:trident')) return
    if (safariRytSpawn(server, p, 'zapdos', 'Блискавка влучила в громовідвід — з грозової хмари злетів Запдос!'))
      p.persistentData.putLong('safari_ryt_zapdos', Date.now())
  })
})

// Мьюту: зразок ДНК Мю в машині злиття генів (працює лише від обертання Create — див. fabryka.js)
BlockEvents.rightClicked('cobblemon_incubator:gene_fusion', event => {
  let p = event.player
  if (String(event.hand) != 'MAIN_HAND' || String(p.mainHandItem.id) != 'safari:zrazok_dnk_mew') return
  if (safariRytCooldownLeft(p, 'mewtwo') > 0) { p.setStatusMessage(Text.of('§7Машина ще остигає після минулого експерименту')); event.cancel(); return }
  p.mainHandItem.shrink(1)
  if (safariRytSpawn(event.block.level.server, p, 'mewtwo', 'Машина злиття генів вибухнула світлом — з неї вийшов Мьюту!', 0, 3))
    p.persistentData.putLong('safari_ryt_mewtwo', Date.now())
  event.cancel()
})

ServerEvents.commandRegistry(event => {
  const Commands = event.commands
  event.register(Commands.literal('rytual').executes(ctx => {
    let p = ctx.source.getPlayer()
    if (!p) return 0
    let hand = String(p.mainHandItem.id)
    let list = SAFARI_RYT.filter(r => r.item == hand)
    if (!list.length) { p.tell(Text.of('§7Візьми в руку ключовий предмет легенди — і я скажу, чого бракує.')); return 1 }
    list.forEach(r => {
      let pred = safariRytPred(p.server, p, r.sp), extra = !r.extra || r.extra(p, safariRytState)
      let left = safariRytCooldownLeft(p, r.sp)
      p.tell(Text.of('§d✦ ' + r.ua + '§7: ' + r.why))
      p.tell(Text.of('§7   місце/погода/час: ' + (pred ? '§aтак' : '§cні') + (r.extra ? '§7 · особлива умова: ' + (extra ? '§aтак' : '§cні') : '') +
        '§7 · відпочинок: ' + (left > 0 ? '§c' + Math.ceil(left / 60000) + ' хв' : '§aготово')))
    })
    return 1
  }))
})
