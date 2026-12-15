// Перенесено зі «Світла Дали».
// Могила не в лаві: якщо Gravestone поставив могилу в лаву (або в лаву поруч), через мить
// переносимо її на найближчий безпечний берег (до 24 блоків), разом із речами.
function safariGsBad(id) {
  return id.indexOf('lava') >= 0 || id.indexOf('fire') >= 0 || id.indexOf('magma') >= 0
}
function safariGsAirLike(id) {
  return id == 'minecraft:air' || id == 'minecraft:cave_air' || id == 'minecraft:short_grass' || id == 'minecraft:tall_grass' || id == 'minecraft:snow' || id == 'minecraft:fern'
}
function safariGsSafeSpot(level, x, y, z) {
  for (let r = 1; r <= 24; r++) {
    let best = null, bestD = 1e9
    for (let dx = -r; dx <= r; dx++) {
      for (let dz = -r; dz <= r; dz++) {
        if (Math.max(Math.abs(dx), Math.abs(dz)) != r) continue
        for (let dy = 8; dy >= -8; dy--) {
          let yy = y + dy
          let here = String(level.getBlock(x + dx, yy, z + dz).id)
          if (!safariGsAirLike(here)) continue
          let below = String(level.getBlock(x + dx, yy - 1, z + dz).id)
          if (safariGsAirLike(below) || safariGsBad(below) || below.indexOf('water') >= 0) continue
          let up = String(level.getBlock(x + dx, yy + 1, z + dz).id)
          if (safariGsBad(up)) continue
          let ok = true
          let n = [[1, 0], [-1, 0], [0, 1], [0, -1]]
          for (let i = 0; i < 4 && ok; i++) if (safariGsBad(String(level.getBlock(x + dx + n[i][0], yy, z + dz + n[i][1]).id))) ok = false
          if (!ok) continue
          let d = dx * dx + dz * dz + dy * dy * 2
          if (d < bestD) { bestD = d; best = { x: x + dx, y: yy, z: z + dz } }
          break
        }
      }
    }
    if (best) return best
  }
  return null
}

EntityEvents.death('minecraft:player', event => {
  let p = event.entity
  let server = event.server
  let level = p.level
  let x0 = Math.floor(p.x), y0 = Math.floor(p.y), z0 = Math.floor(p.z)
  let dim = String(level.getDimension())
  let name = p.getGameProfile().getName()
  let uuid = String(p.getStringUuid())
  server.scheduleInTicks(5, () => {
    try {
      // знайти могилу біля місця смерті
      let g = null
      for (let r = 0; r <= 4 && !g; r++)
        for (let dx = -r; dx <= r && !g; dx++)
          for (let dz = -r; dz <= r && !g; dz++)
            for (let dy = -4; dy <= 6 && !g; dy++)
              if (String(level.getBlock(x0 + dx, y0 + dy, z0 + dz).id) == 'gravestone:gravestone') g = { x: x0 + dx, y: y0 + dy, z: z0 + dz }
      if (!g) return
      safariGsRemember(server, uuid, dim, g)
      let nb = [[0, -1, 0], [0, 1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]]
      let inLava = false
      for (let i = 0; i < nb.length; i++) if (safariGsBad(String(level.getBlock(g.x + nb[i][0], g.y + nb[i][1], g.z + nb[i][2]).id))) inLava = true
      if (!inLava) return
      let s = safariGsSafeSpot(level, g.x, g.y, g.z)
      if (!s) { server.runCommandSilent('tellraw ' + name + ' {"text":"⚠ Могила в лаві, і поруч немає безпечного берега. Координати: ' + g.x + ' ' + g.y + ' ' + g.z + '","color":"red"}'); return }
      let pre = 'execute in ' + dim + ' run '
      server.runCommandSilent(pre + 'clone ' + g.x + ' ' + g.y + ' ' + g.z + ' ' + g.x + ' ' + g.y + ' ' + g.z + ' ' + s.x + ' ' + s.y + ' ' + s.z + ' replace move')
      if (String(level.getBlock(s.x, s.y, s.z).id) == 'gravestone:gravestone') {
        safariGsRemember(server, uuid, dim, s)
        server.runCommandSilent('tellraw ' + name + ' [{"text":"⚰ Могилу витягли з лави на берег: ","color":"gold"},{"text":"' + s.x + ' ' + s.y + ' ' + s.z + '","color":"yellow"}]')
      }
    } catch (e) { console.warn('Могила: ' + e) }
  })
})

// ---- Квиток до могили: після відродження видається безкоштовний одноразовий квиток,
// ПКМ — телепорт до власної могили (без досвіду). Діє, поки могила стоїть.
function safariGsRemember(server, uuid, dim, pos) {
  server.persistentData.putString('safari_grave_' + uuid, dim + '|' + pos.x + '|' + pos.y + '|' + pos.z)
}
const SAFARI_GS_Tag = Java.loadClass('net.minecraft.nbt.CompoundTag')

PlayerEvents.respawned(event => {
  let p = event.player, server = event.server
  let uuid = String(p.getStringUuid()), name = String(p.getGameProfile().getName())
  server.scheduleInTicks(20, () => {
    let key = 'safari_grave_' + uuid
    if (!server.persistentData.contains(key)) return
    let v = String(server.persistentData.getString(key)).split('|')
    server.persistentData.remove(key)
    let pl = server.getPlayerList().getPlayer(p.getUuid())
    if (!pl) return
    let st = Item.of('safari:kvytok_mohyla')
    let t = new SAFARI_GS_Tag()
    t.putString('gdim', v[0]); t.putInt('gx', parseInt(v[1])); t.putInt('gy', parseInt(v[2])); t.putInt('gz', parseInt(v[3])); t.putString('gowner', uuid)
    st.setCustomData(t)
    st.setLore([
      Text.of({ text: 'Могила: ' + v[1] + ' ' + v[2] + ' ' + v[3], color: 'gray', italic: false }),
      Text.of({ text: v[0].replace('minecraft:', ''), color: 'dark_gray', italic: false }),
      Text.of({ text: 'ПКМ — на місце загибелі. Безкоштовно, один раз.', color: 'dark_green', italic: true })
    ])
    pl.give(st)
    pl.tell(Text.of('§6⚰ Тобі видано §eКвиток до могили§6. §7ПКМ — і ти біля своїх речей.'))
  })
})

function safariKvytokUse(event) {
  let p = event.player, st = event.item, server = p.getServer()
  if (!p || p.level.isClientSide()) return
  let t = st.getCustomData()
  if (!t || !t.contains('gx')) { p.tell(Text.of('§7Квиток порожній.')); st.shrink(1); return }
  if (String(t.getString('gowner')) != String(p.getStringUuid())) { p.tell(Text.of('§cЦе квиток до чужої могили.')); return }
  let dim = String(t.getString('gdim')), x = t.getInt('gx'), y = t.getInt('gy'), z = t.getInt('gz')
  let lvl = server.getLevel(dim)
  if (!lvl || String(lvl.getBlock(x, y, z).id) != 'gravestone:gravestone') {
    p.tell(Text.of('§7Могили на ' + x + ' ' + y + ' ' + z + ' вже нема — квиток анульовано.'))
    st.shrink(1); return
  }
  st.shrink(1)
  server.runCommandSilent('execute in ' + dim + ' run tp ' + p.getStringUuid() + ' ' + (x + 0.5) + ' ' + (y + 1) + ' ' + (z + 0.5))
  server.runCommandSilent('execute in ' + dim + ' positioned ' + x + ' ' + (y + 1) + ' ' + z + ' run playsound minecraft:block.portal.travel master @a[distance=..16] ~ ~ ~ 0.3 1.5')
  p.tell(Text.of('§6⚰ Прибув до могили. §7Забирай речі — ПКМ по надгробку.'))
}

ItemEvents.rightClicked('safari:kvytok_mohyla', event => {
  safariKvytokUse(event)
  event.cancel()   // увага: cancel зупиняє обробник — тільки в кінці
})
