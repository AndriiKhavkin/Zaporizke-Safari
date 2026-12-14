// Сільські медпункти: усе, що стоїть на «Плитці медпункту» (до 8 блоків над нею), не можна зламати
// у виживанні, а вибухи поруч гасяться. Плитка сама незламна.
const SAFARI_PLYTKA = 'safari:plytka_medpunktu'
function safariInMedpunkt(level, x, y, z) {
  for (let dy = -1; dy <= 8; dy++) {
    if (String(level.getBlock(x, y - dy, z).id) == SAFARI_PLYTKA) return true
  }
  return false
}
// Те саме для будівель міст (Cities & Structures) і стадіонів RGS: ламати не можна, відкривати скрині — можна.
// Рослини, листя й трава ламаються вільно.
function safariProtected(server, b) {
  return server.runCommandSilent('execute in ' + String(b.dimension) + ' positioned ' + b.x + ' ' + b.y + ' ' + b.z + ' if predicate safari:zakhyshcheno') > 0
}
function safariSoftBlock(b) {
  try { return b.hasTag('minecraft:leaves') || b.hasTag('minecraft:flowers') || b.hasTag('minecraft:crops') || b.hasTag('minecraft:replaceable') || b.hasTag('minecraft:saplings') } catch (e) { return false }
}
BlockEvents.broken(event => {
  let p = event.player
  if (!p || p.isCreative()) return
  let b = event.block
  if (String(b.id) == SAFARI_PLYTKA || safariInMedpunkt(b.level, b.x, b.y, b.z)) {
    p.setStatusMessage(Text.of('§c✚ Це медпункт громади — тут нічого не ламають'))
    event.cancel()
    return
  }
  if (!safariSoftBlock(b) && safariProtected(b.level.server, b)) {
    p.setStatusMessage(Text.of('§c⌂ Це будівля громади — ламати не можна, але скрині відкривати можна'))
    event.cancel()
  }
})
LevelEvents.beforeExplosion(event => {
  let lvl = event.level, ex = event.x, ey = event.y, ez = event.z
  if (ex === undefined || ex === null) { try { let v = event.getPosition(); ex = v.x(); ey = v.y(); ez = v.z() } catch (e) { return } }
  let x0 = Math.floor(ex), y0 = Math.floor(ey), z0 = Math.floor(ez)
  let dim = ''
  try { dim = String(lvl.dimension().location()) } catch (e) { }
  if (dim && lvl.server.runCommandSilent('execute in ' + dim + ' positioned ' + x0 + ' ' + y0 + ' ' + z0 + ' if predicate safari:zakhyshcheno') > 0) { event.cancel(); return }
  for (let dx = -6; dx <= 6; dx++) for (let dz = -6; dz <= 6; dz++) for (let dy = -6; dy <= 2; dy++) {
    if (String(lvl.getBlock(x0 + dx, y0 + dy, z0 + dz).id) == SAFARI_PLYTKA) { event.cancel(); return }
  }
})
