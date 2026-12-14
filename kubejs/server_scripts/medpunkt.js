// Сільські медпункти: усе, що стоїть на «Плитці медпункту» (до 8 блоків над нею), не можна зламати
// у виживанні, а вибухи поруч гасяться. Плитка сама незламна.
const SAFARI_PLYTKA = 'safari:plytka_medpunktu'
function safariInMedpunkt(level, x, y, z) {
  for (let dy = -1; dy <= 8; dy++) {
    if (String(level.getBlock(x, y - dy, z).id) == SAFARI_PLYTKA) return true
  }
  return false
}
BlockEvents.broken(event => {
  let p = event.player
  if (!p || p.isCreative()) return
  let b = event.block
  if (String(b.id) == SAFARI_PLYTKA || safariInMedpunkt(b.level, b.x, b.y, b.z)) {
    p.setStatusMessage(Text.of('§c✚ Це медпункт громади — тут нічого не ламають'))
    event.cancel()
  }
})
LevelEvents.beforeExplosion(event => {
  let lvl = event.level, ex = event.x, ey = event.y, ez = event.z
  if (ex === undefined || ex === null) { try { let v = event.getPosition(); ex = v.x(); ey = v.y(); ez = v.z() } catch (e) { return } }
  let x0 = Math.floor(ex), y0 = Math.floor(ey), z0 = Math.floor(ez)
  for (let dx = -6; dx <= 6; dx++) for (let dz = -6; dz <= 6; dz++) for (let dy = -6; dy <= 2; dy++) {
    if (String(lvl.getBlock(x0 + dx, y0 + dy, z0 + dz).id) == SAFARI_PLYTKA) { event.cancel(); return }
  }
})
