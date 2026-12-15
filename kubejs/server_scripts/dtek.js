// СВІЙ ДТЕК (перенесено зі «Світла Дали», переписано на JS).
// Коли в світі з'являється перша мідна котушка Create New Age (або минув 15-й день), уночі можливі
// екстрені відключення: темрява на 60 с, а машини покемонів, поставлені гравцем, не працюють (fabryka.js).
// Власний генератор — Стірлінг (New Age) або дизель — дає назавжди імунітет (тег safari.energy).
const SAFARI_GENERATORS = ['create_new_age:stirling_engine', 'createdieselgenerators:diesel_engine',
  'createdieselgenerators:large_diesel_engine', 'createdieselgenerators:huge_diesel_engine']
SAFARI_GENERATORS.forEach(id => {
  BlockEvents.placed(id, event => {
    let p = event.player
    if (!p || p.getTags().contains('safari.energy')) return
    p.addTag('safari.energy')
    p.tell(Text.of('§a⚡ Власний генератор! §7Відключення ДТЕК тобі тепер не страшні — і медпункт удома працюватиме завжди.'))
  })
})
BlockEvents.placed('create_new_age:generator_coil', event => {
  let server = event.block.level.server
  if (server.persistentData.getBoolean('safari_dtek_on')) return
  server.persistentData.putBoolean('safari_dtek_on', true)
  server.tell(Text.of('§e⚡ ДТЕК: §7в краї з\'явилася електрика — а з нею й графіки відключень. Тримайтесь.'))
})

let safariDtek = { t: 0, day: -1 }
function safariBlackout(server) {
  let ow = server.getLevel('minecraft:overworld')
  server.persistentData.putLong('safari_blackout_until', ow.getTime() + 1200)
  server.tell(Text.of('§e§l⚡ ДТЕК: §r§fзастосовано екстрені відключення в регіоні. Тримайтесь.'))
  server.runCommandSilent('execute as @a[tag=!safari.energy] at @s run playsound minecraft:block.beacon.deactivate master @s ~ ~ ~ 1 0.8')
  server.runCommandSilent('effect give @a[tag=!safari.energy] minecraft:darkness 60 0 true')
  server.runCommandSilent('tellraw @a[tag=safari.energy] {"text":"У тебе власний генератор. Тобі байдуже.","color":"green","italic":true}')
}
ServerEvents.tick(event => {
  if (++safariDtek.t % 20 != 0) return
  let server = event.server, ow = server.getLevel('minecraft:overworld')
  if (!ow) return
  let tod = ow.getDayTime() % 24000, day = Math.floor(ow.getDayTime() / 24000)
  if (tod < 18000 || tod >= 18040 || safariDtek.day == day) return
  safariDtek.day = day
  if (!server.persistentData.getBoolean('safari_dtek_on') && day < 15) return
  if (Math.random() < 1 / 3) safariBlackout(server)
})
ServerEvents.commandRegistry(event => {
  event.register(event.commands.literal('dtek').requires(s => s.hasPermission(2)).executes(ctx => { safariBlackout(ctx.source.server); return 1 }))
})
