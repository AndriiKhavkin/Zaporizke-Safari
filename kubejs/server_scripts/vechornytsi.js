// Вечорниці: коли сонце сідає, усі гравці біля палаючого багаття (радіус 6)
// отримують регенерацію й удачу на ніч. Якщо біля одного багаття двоє і більше — ще й силу.
let safariLastDay = -1
function safariNearCampfire(level, p) {
  let x0 = Math.floor(p.x), y0 = Math.floor(p.y), z0 = Math.floor(p.z)
  for (let dx = -6; dx <= 6; dx++) for (let dy = -2; dy <= 2; dy++) for (let dz = -6; dz <= 6; dz++) {
    let b = level.getBlock(x0 + dx, y0 + dy, z0 + dz)
    let id = String(b.id)
    if ((id == 'minecraft:campfire' || id == 'minecraft:soul_campfire') && String(b.properties.get('lit')) == 'true')
      return (x0 + dx) + ',' + (y0 + dy) + ',' + (z0 + dz)
  }
  return null
}
ServerEvents.tick(event => {
  let server = event.server
  let level = server.getLevel('minecraft:overworld')
  let t = level.getDayTime()
  if (t % 24000 != 12500) return            // захід сонця
  let day = Math.floor(t / 24000)
  if (day == safariLastDay) return
  safariLastDay = day
  let fires = {}, guests = []
  level.players.forEach(p => {
    let f = safariNearCampfire(level, p)
    if (!f) return
    guests.push([p, f]); fires[f] = (fires[f] || 0) + 1
  })
  if (!guests.length) return
  guests.forEach(g => {
    let p = g[0], name = p.username
    server.runCommandSilent('effect give ' + name + ' minecraft:regeneration 120 0')
    server.runCommandSilent('effect give ' + name + ' minecraft:luck 600 0')
    if (fires[g[1]] >= 2) server.runCommandSilent('effect give ' + name + ' minecraft:strength 600 0')
    p.persistentData.putInt('safari_vechornytsi', p.persistentData.getInt('safari_vechornytsi') + 1)
  })
  let names = guests.map(g => g[0].username).join(', ')
  server.tell(Text.of('§6🔥 Вечорниці! §eБіля багаття: §f' + names + '§7. Пісні, куліш і трохи удачі на ніч.'))
})
