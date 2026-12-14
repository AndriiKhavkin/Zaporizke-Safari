// Шайні: коли поруч з'являється дикий блискучий покемон — оголошення в чат з точкою для JourneyMap,
// звук і підсвітка на 2 хвилини, щоб його було видно крізь стіни.
function safariDim(level) {
  let d = level.dimension
  try { if (typeof d == 'function') d = level.dimension() } catch (e) { }
  try { if (d.location) d = d.location() } catch (e) { }
  return String(d)
}
function safariPokemonOf(entity) {
  try { return entity.getPokemon() } catch (e) { return null }
}
EntityEvents.spawned('cobblemon:pokemon', event => {
  let e = event.entity
  if (e.persistentData.getBoolean('safari_shiny_seen')) return
  let p = safariPokemonOf(e)
  if (!p) return
  let shiny = false, wild = true, name = '?'
  try { shiny = p.getShiny() } catch (x) { }
  if (!shiny) return
  try { wild = p.getOwnerUUID() == null } catch (x) { }
  if (!wild) return
  try { name = String(p.getSpecies().getTranslatedName().getString()) } catch (x) { try { name = String(p.getSpecies().getName()) } catch (y) { } }
  e.persistentData.putBoolean('safari_shiny_seen', true)
  let server = e.level.server
  let x = Math.floor(e.x), y = Math.floor(e.y), z = Math.floor(e.z)
  let dim = safariDim(e.level)
  // чекаємо секунду, щоб сутність повністю з'явилась у світі
  server.scheduleInTicks(20, () => {
    if (!e.isAlive()) return
    server.runCommandSilent('effect give ' + e.uuid + ' minecraft:glowing 120 0 true')
    let near = []
    e.level.getPlayers().forEach(pl => { if (pl.distanceTo(e) < 160) near.push(pl) })
    if (near.length == 0) return
    near.forEach(pl => server.runCommandSilent('playsound minecraft:block.amethyst_block.chime master ' + pl.username + ' ' + pl.x + ' ' + pl.y + ' ' + pl.z + ' 1 1.6'))
    server.runCommandSilent('particle minecraft:end_rod ' + e.x + ' ' + (e.y + 1) + ' ' + e.z + ' 0.6 1 0.6 0.02 60 force')
    server.tell(Text.of('§e✨ Блискучий §6§l' + name + '§r§e з\'явився біля §f' + near.map(pl => pl.username).join(', ') + '§e!'))
    server.tell(Text.of('§7   [name:"✨ ' + name + '", x:' + x + ', y:' + y + ', z:' + z + ', dim:' + dim + ']'))
  })
})
