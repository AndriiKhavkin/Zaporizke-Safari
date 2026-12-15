// ЗОРЕПАД: рідкісна ніч, коли з неба падають шайні-покемони.
//  • Сам собою: щоночі шанс 4% (оператор: /zorepad — запустити зараз, /zorepad stop — зупинити).
//  • Ритуал: Зоряна свічка (дуже дорогий крафт). ПКМ уночі під відкритим небом —
//    особистий зорепад на 3 хвилини: щохвилини поруч падає шайні-покемон (усього три).
const SAFARI_ZOR_POOL = 'abra absol aerodactyl aipom alomomola amaura anorith applin archen arctovish arctozolt aron arrokuda audino axew azurill bagon baltoy barboach basculegion basculin beldum bellsprout bergmite bidoof binacle blitzle bonsly bouffalant bounsweet bramblin bronzor bruxish budew buizel bulbasaur buneary bunnelby burmy cacnea capsakid carbink carnivine carvanha caterpie cetoddle charcadet charmander chatot cherubi chespin chewtle chikorita chimchar chinchou chingling clamperl clauncher cleffa clobbopus clodsire combee comfey corphish corsola cottonee crabrawler cramorant cranidos croagunk cryogonal cubchoo cubone cufant cursola cutiefly cyclizar cyndaquil darumaka dedenne deerling deino delibird dewpider dhelmise diglett ditto doduo dondozo dracovish dracozolt drampa dratini dreepy drifloon drilbur drowzee druddigon ducklett dunsparce duraludon durant duskull dwebble eevee eiscue ekans electrike elekid elgyem emolga espurr exeggcute falinks farfetchd feebas fennekin ferroseed fidough finizen finneon flabebe flamigo fletchling flittle fomantis foongus frillish froakie fuecoco furfrou gastly geodude gible gimmighoul girafarig glameow gligar glimmet goldeen golett goomy gossifleur gothita greavard grimer grookey growlithe grubbin happiny hatenna hawlucha heatmor helioptile heracross hippopotas honedge hoothoot hoppip horsea houndour igglybuff illumise impidimp indeedee inkay jangmoo joltik kabuto kangaskhan karrablast kecleon klawf klefki klink koffing komala krabby kricketot lapras larvesta larvitar lechonk ledyba lickitung lileep lillipup litleo litten litwick lotad lunatone luvdisc machop magby magikarp magnemite makuhita mankey mantyke maractus mareanie mareep maschiff mawile meditite meowth mienfoo milcery miltank mimejr mimikyu minccino minior minun misdreavus morelull morpeko mrrime mudbray mudkip munchlax munna murkrow nacli natu nickit nidoranf nidoranm nincada noibat nosepass numel nymble obstagoon oddish omanyte onix oricorio orthworm oshawott overqwil pachirisu pancham panpour pansage pansear paras patrat pawniard perrserker petilil phanpy phantump pichu pidgey pidove pikipek pincurchin pineco pinsir piplup plusle poliwag poltchageist ponyta poochyena popplio porygon psyduck pumpkaboo purrloin pyukumuku quaxly qwilfish ralts rattata relicanth rellor remoraid rhyhorn riolu rockruff roggenrola rolycoly rookidee rotom rowlet rufflet runerigus sableye salandit sandile sandshrew sandygast sawk scatterbug scorbunny scraggy scyther seedot seel sentret seviper sewaddle shedinja shellder shellos shelmet shieldon shinx shroodle shroomish shuckle shuppet sigilyph silicobra sinistea sirfetchd sizzlipede skarmory skiddo skitty skorupi skrelp skwovet slakoth slowpoke slugma smeargle smoliv smoochum sneasel sneasler snivy snom snorunt snover snubbull sobble solosis solrock spearow spheal spinarak spinda spiritomb spoink sprigatito spritzee squawkabilly squirtle stantler starly staryu stonjourner stufful stunfisk stunky sunkern surskit swablu swinub swirlix tadbulb taillow tandemaus tangela tarountula tatsugiri tauros teddiursa tentacool tepig throh timburr tinkatink tirtouga toedscool togedemaru togepi torchic torkoal totodile toxel trapinch treecko tropius trubbish turtonator turtwig tympole tynamo tyrogue tyrunt unown vanillite varoom veluza venipede venonat volbeat voltorb vulpix wailmer wattrel weedle whismur wiglett wimpod wingull wishiwashi woobat wooloo wooper wurmple wynaut yamask yamper yanma yungoos zangoose zigzagoon zorua zubat'.split(' ')
const SAFARI_ZOR_CHANCE = 0.04
let safariZor = { until: -1, day: -1, personal: {}, t: 0 }

function safariZorSpawn(server, p) {
  let sp = SAFARI_ZOR_POOL[Math.floor(Math.random() * SAFARI_ZOR_POOL.length)]
  let a = Math.random() * Math.PI * 2, r = 6 + Math.random() * 10
  let x = Math.floor(p.x + Math.cos(a) * r), z = Math.floor(p.z + Math.sin(a) * r)
  let y = p.level.getHeight('motion_blocking_no_leaves', x, z)
  let lvl = 5 + Math.floor(Math.random() * 30)
  let ok = server.runCommandSilent('execute in minecraft:overworld run pokespawnat ' + x + ' ' + y + ' ' + z + ' ' + sp + ' shiny=true level=' + lvl)
  if (!ok) { console.warn('[safari] зорепад: не вдалося викликати ' + sp); return }
  server.runCommandSilent('execute in minecraft:overworld run particle minecraft:firework ' + x + ' ' + (y + 12) + ' ' + z + ' 0.3 6 0.3 0.02 80 force')
  server.runCommandSilent('execute in minecraft:overworld run playsound minecraft:entity.firework_rocket.twinkle master @a ' + x + ' ' + y + ' ' + z + ' 2 1.2')
  p.tell(Text.of('§e§l✧ §r§eЗірка впала неподалік... §7(' + (x - Math.floor(p.x)) + ', ' + (z - Math.floor(p.z)) + ' від тебе)'))
}

function safariZorStart(server, ticks) {
  let ow = server.getLevel('minecraft:overworld')
  safariZor.until = ow.getTime() + ticks
  server.runCommandSilent('title @a times 10 70 20')
  server.runCommandSilent('title @a subtitle {"text":"Виходь під небо — зірки падають покемонами","color":"gray"}')
  server.runCommandSilent('title @a title {"text":"✧ ЗОРЕПАД ✧","color":"gold","bold":true}')
  server.runCommandSilent('execute as @a at @s run playsound minecraft:block.amethyst_block.resonate master @s ~ ~ ~ 1 0.6')
  server.tell(Text.of('§6§l✧ Зорепад! §r§7Цієї ночі шайні-покемони падають з неба. Загадуй бажання.'))
}

function safariZorUnderSky(p) {
  return String(p.level.dimension) == 'minecraft:overworld' && !p.isSpectator() && p.level.canSeeSky(p.blockPosition())
}

ServerEvents.tick(event => {
  if (++safariZor.t % 20 != 0) return
  let server = event.server, ow = server.getLevel('minecraft:overworld')
  if (!ow) return
  let now = ow.getTime(), tod = ow.getDayTime() % 24000, day = Math.floor(ow.getDayTime() / 24000)
  // жереб раз на ніч
  if (tod >= 13000 && tod < 13040 && safariZor.day != day) {
    safariZor.day = day
    if (Math.random() < SAFARI_ZOR_CHANCE) safariZorStart(server, 23000 - tod)
  }
  if (safariZor.until > 0 && safariZor.until <= now) {
    safariZor.until = -1
    server.tell(Text.of('§7✧ Зорепад скінчився. Небо знову спокійне.'))
  }
  let global = safariZor.until > now
  let beat = Math.floor(safariZor.t / 20) % 75 == 0
  let ps = server.getPlayerList().getPlayers()
  for (let i = 0; i < ps.size(); i++) {
    let p = ps.get(i), id = String(p.getStringUuid())
    let pers = safariZor.personal[id]
    if (pers && pers.until <= now) { delete safariZor.personal[id]; p.tell(Text.of('§7✧ Свічка догоріла.')); continue }
    if (!safariZorUnderSky(p)) continue
    if (pers && now >= pers.next) { pers.next = now + 1200; safariZorSpawn(server, p) }
    else if (global && beat && Math.random() < 0.35) safariZorSpawn(server, p)
  }
})

ItemEvents.rightClicked('safari:zoriana_svichka', event => {
  let p = event.player, server = p.server, ow = server.getLevel('minecraft:overworld')
  let tod = ow.getDayTime() % 24000
  if (String(p.level.dimension) != 'minecraft:overworld' || tod < 13000 || tod > 23000) { p.tell(Text.of('§7Свічку запалюють уночі під зорями — не тут і не зараз.')); return }
  if (!p.level.canSeeSky(p.blockPosition())) { p.tell(Text.of('§7Над головою має бути відкрите небо.')); return }
  let id = String(p.getStringUuid())
  if (safariZor.personal[id]) { p.tell(Text.of('§7Одна свічка вже горить.')); return }
  event.item.shrink(1)
  safariZor.personal[id] = { until: ow.getTime() + 3700, next: ow.getTime() + 100 }
  server.runCommandSilent('execute as ' + id + ' at @s run particle minecraft:end_rod ~ ~2 ~ 0.5 3 0.5 0.02 200 force')
  server.runCommandSilent('execute as ' + id + ' at @s run playsound minecraft:block.beacon.power_select master @a ~ ~ ~ 1 1.4')
  server.tell(Text.of('§6✧ ' + p.username + ' запалив Зоряну свічку. §7Три зірки впадуть до нього.'))
})

ServerEvents.recipes(event => {
  event.shaped('safari:zoriana_svichka', ['DCD', 'EAE', 'DND'], {
    D: 'minecraft:diamond_block', E: 'minecraft:emerald_block', C: 'minecraft:echo_shard',
    A: 'minecraft:amethyst_cluster', N: 'cobblemon:rare_candy'
  }).id('safari:zoriana_svichka')
})

ServerEvents.commandRegistry(event => {
  const Commands = event.commands
  event.register(Commands.literal('zorepad').requires(s => s.hasPermission(2))
    .executes(ctx => {
      let ow = ctx.source.server.getLevel('minecraft:overworld')
      safariZorStart(ctx.source.server, Math.max(2400, 23000 - ow.getDayTime() % 24000))
      return 1
    })
    .then(Commands.literal('stop').executes(ctx => { safariZor.until = 1; return 1 })))
})
