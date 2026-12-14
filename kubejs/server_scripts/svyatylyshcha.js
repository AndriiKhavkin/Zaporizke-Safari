// Святилища «Кам'яна баба». Хто стоїть AFK у радіусі 6 блоків від баби хоча б хвилину,
// той кожні 20 секунд має шанс приманити легендарного покемона. Компанією шанс вищий.
// Після появи легендарки святилище «відпочиває» 30 хвилин реального часу.
const SAFARI_SHRINE = {
  block: 'safari:kamiana_baba',
  radius: 6,
  afkSeconds: 60,        // скільки стояти, щоб баба «помітила»
  rollEvery: 20,         // секунд між кидками
  chance: 0.02,          // базовий шанс за кидок (≈ раз на 17 хв для одного гравця)
  perExtraPlayer: 0.01,  // +1% за кожного друга поруч
  cooldownMs: 30 * 60 * 1000,
  level: 70
}
// Пули легендарок. Обирається перший пул, умова якого виконується.
const SAFARI_LEGENDS = [
  { name: 'Край', when: c => c.dim.indexOf('the_end') >= 0, pool: ['eternatus', 'necrozma'] },
  { name: 'Небо', when: c => c.y >= 150, pool: ['rayquaza'] },
  { name: 'Незер', when: c => c.dim.indexOf('nether') >= 0, pool: ['moltres', 'chiyu', 'hoopa'] },
  { name: 'Гроза', when: c => c.thunder, pool: ['zapdos', 'thundurus', 'tornadus', 'regieleki'] },
  { name: 'Злива', when: c => c.rain && /ocean|beach|river|swamp/.test(c.biome), pool: ['kyogre'] },
  { name: 'Вода', when: c => /ocean|beach|river|swamp/.test(c.biome), pool: ['lugia', 'latias'] },
  { name: 'Сніги', when: c => /snow|frozen|ice|grove|jagged/.test(c.biome), pool: ['articuno', 'regice', 'kyurem', 'calyrex'] },
  { name: 'Гори', when: c => /peak|mountain|stony|hills|windswept|badlands/.test(c.biome), pool: ['regirock', 'registeel', 'landorus', 'regidrago', 'zamazenta'] },
  { name: 'Ліс', when: c => /forest|jungle|taiga|cherry/.test(c.biome), pool: ['xerneas', 'zarude', 'zacian'] },
  { name: 'Світанок', when: c => c.time >= 23000 || c.time < 1000, pool: ['hooh'] },
  { name: 'Ніч', when: c => c.night, pool: ['latios', 'enamorus'] },
  { name: 'Степ', when: c => true, pool: ['mew', 'mewtwo', 'kubfu', 'zygarde', 'regigigas'] }
]

let safariAfk = {}
let safariShrineT = 0

function safariShrineDim(level) {
  let d = level.dimension
  try { if (typeof d == 'function') d = level.dimension() } catch (e) { }
  try { if (d.location) d = d.location() } catch (e) { }
  return String(d)
}
function safariBiome(level, x, y, z) {
  try { return String(level.getBlock(x, y, z).biomeId) } catch (e) { }
  try { return String(level.getBiome(BlockPos(x, y, z)).unwrapKey().get().location()) } catch (e) { }
  return ''
}
function safariFindShrine(level, p) {
  let r = SAFARI_SHRINE.radius, x0 = Math.floor(p.x), y0 = Math.floor(p.y), z0 = Math.floor(p.z)
  for (let dy = -3; dy <= 3; dy++) for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) {
    if (String(level.getBlock(x0 + dx, y0 + dy, z0 + dz).id) == SAFARI_SHRINE.block)
      return [x0 + dx, y0 + dy, z0 + dz]
  }
  return null
}
function safariShrineCtx(level, pos) {
  let t = level.getDayTime() % 24000
  return { dim: safariShrineDim(level), biome: safariBiome(level, pos[0], pos[1], pos[2]), y: pos[1], time: t,
           thunder: level.isThundering(), rain: level.isRaining(), night: t > 13000 && t < 23000 }
}
function safariSpawnLegend(server, level, pos, players) {
  let dim = safariShrineDim(level)
  let ctx = safariShrineCtx(level, pos)
  let group = SAFARI_LEGENDS.find(g => g.when(ctx))
  let species = group.pool[Math.floor(Math.random() * group.pool.length)]
  let sx = pos[0] + 0.5, sy = pos[1] + 1, sz = pos[2] + 2.5
  let props = species + ' level=' + SAFARI_SHRINE.level
  let ok = server.runCommandSilent('execute in ' + dim + ' run pokespawnat ' + sx + ' ' + sy + ' ' + sz + ' ' + props)
  if (!ok) ok = server.runCommandSilent('execute in ' + dim + ' run spawnpokemonat ' + sx + ' ' + sy + ' ' + sz + ' ' + props)
  if (!ok) { console.warn('[safari] святилище: не вдалося викликати ' + props); return false }
  server.runCommandSilent('execute in ' + dim + ' run particle minecraft:soul_fire_flame ' + sx + ' ' + sy + ' ' + sz + ' 1 1.5 1 0.05 200 force')
  server.runCommandSilent('execute in ' + dim + ' run playsound minecraft:entity.wither.spawn master @a ' + sx + ' ' + sy + ' ' + sz + ' 0.6 1.4')
  let names = players.map(p => p.username).join(', ')
  server.tell(Text.of('§5§l⚡ Кам\'яна баба прокинулась! §r§dБіля святилища (' + group.name + ') з\'явився легендарний покемон. Свідки: §f' + names))
  server.tell(Text.of('§7   [name:"Святилище", x:' + pos[0] + ', y:' + pos[1] + ', z:' + pos[2] + ', dim:' + dim + ']'))
  return true
}

ServerEvents.tick(event => {
  if (++safariShrineT % (20 * SAFARI_SHRINE.rollEvery) != 0) return
  let server = event.server
  let shrines = {}
  server.getPlayerList().getPlayers().forEach(p => {
    if (p.isSpectator()) return
    let key = String(p.uuid), prev = safariAfk[key]
    let moved = !prev || Math.abs(prev.x - p.x) + Math.abs(prev.y - p.y) + Math.abs(prev.z - p.z) > 0.6
    let secs = moved ? 0 : prev.secs + SAFARI_SHRINE.rollEvery
    safariAfk[key] = { x: p.x, y: p.y, z: p.z, secs: secs }
    if (secs < SAFARI_SHRINE.afkSeconds) return
    let level = p.level
    let pos = safariFindShrine(level, p)
    if (!pos) return
    let k = safariShrineDim(level) + '|' + pos.join(',')
    if (!shrines[k]) shrines[k] = { level: level, pos: pos, players: [] }
    shrines[k].players.push(p)
  })
  Object.keys(shrines).forEach(k => {
    let s = shrines[k]
    let cdKey = 'safari_shrine_' + k.replace(/[^a-z0-9,_-]/gi, '_')
    let last = server.persistentData.getLong(cdKey)
    let left = SAFARI_SHRINE.cooldownMs - (Date.now() - last)
    if (left > 0) {
      s.players.forEach(p => p.setStatusMessage(Text.of('§8Кам\'яна баба відпочиває ще ' + Math.ceil(left / 60000) + ' хв')))
      return
    }
    let chance = SAFARI_SHRINE.chance + SAFARI_SHRINE.perExtraPlayer * (s.players.length - 1)
    s.players.forEach(p => p.setStatusMessage(Text.of('§7☾ Кам\'яна баба слухає… §8(шанс ' + Math.round(chance * 1000) / 10 + '% кожні ' + SAFARI_SHRINE.rollEvery + ' с)')))
    let x = s.pos[0] + 0.5, y = s.pos[1] + 1.2, z = s.pos[2] + 0.5
    server.runCommandSilent('execute in ' + safariShrineDim(s.level) + ' run particle minecraft:enchant ' + x + ' ' + y + ' ' + z + ' 0.4 0.6 0.4 0.5 30')
    if (Math.random() < chance && safariSpawnLegend(server, s.level, s.pos, s.players))
      server.persistentData.putLong(cdKey, Date.now())
  })
})

ServerEvents.recipes(event => {
  event.shaped('safari:kamiana_baba', ['SGS', 'SMS', 'SPS'], {
    S: 'minecraft:chiseled_stone_bricks', G: 'minecraft:gold_block', M: 'cobblemon:moon_stone', P: 'create:precision_mechanism'
  })
})

// /baba — стан найближчого святилища; /baba test (оператор) — викликати легенду негайно
ServerEvents.commandRegistry(event => {
  const Commands = event.commands
  const status = (ctx, force) => {
    let p = ctx.source.getPlayer()
    if (!p) return 0
    let pos = safariFindShrine(p.level, p)
    if (!pos) { p.tell(Text.of('§7Поруч (6 блоків) немає Кам\'яної баби.')); return 1 }
    let c = safariShrineCtx(p.level, pos)
    let group = SAFARI_LEGENDS.find(g => g.when(c))
    let k = safariShrineDim(p.level) + '|' + pos.join(',')
    let cdKey = 'safari_shrine_' + k.replace(/[^a-z0-9,_-]/gi, '_')
    let left = SAFARI_SHRINE.cooldownMs - (Date.now() - p.server.persistentData.getLong(cdKey))
    let afk = safariAfk[String(p.uuid)]
    p.tell(Text.of('§6Кам\'яна баба §7[' + pos.join(', ') + ']'))
    p.tell(Text.of('§7Біом: §f' + c.biome + ' §7· висота §f' + c.y + ' §7· погода: §f' + (c.thunder ? 'гроза' : c.rain ? 'дощ' : 'ясно')))
    p.tell(Text.of('§7Пул зараз: §e' + group.name + ' §7(' + group.pool.join(', ') + ')'))
    p.tell(Text.of('§7Відпочинок: §f' + (left > 0 ? Math.ceil(left / 60000) + ' хв' : 'готова') + ' §7· твій AFK: §f' + (afk ? afk.secs : 0) + ' с з потрібних ' + SAFARI_SHRINE.afkSeconds))
    if (force) {
      if (safariSpawnLegend(p.server, p.level, pos, [p])) p.server.persistentData.putLong(cdKey, Date.now())
    }
    return 1
  }
  event.register(Commands.literal('baba')
    .executes(ctx => status(ctx, false))
    .then(Commands.literal('test').requires(src => src.hasPermission(2)).executes(ctx => status(ctx, true))))
})
