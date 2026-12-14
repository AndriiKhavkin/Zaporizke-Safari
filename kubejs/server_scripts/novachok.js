// Перший вхід: паспорт тренера, покеболи, трохи їжі і книга квестів.
// Прапорець зберігається в даних гравця, тож набір видається один раз на життя світу.
PlayerEvents.loggedIn(event => {
  let p = event.player, server = event.server
  if (p.persistentData.getBoolean('safari_novachok')) return
  p.persistentData.putBoolean('safari_novachok', true)
  let day = Math.floor(server.getLevel('minecraft:overworld').getDayTime() / 24000) + 1
  p.persistentData.putInt('safari_pasport_day', day)
  p.give('safari:pasport_trenera')
  p.give('ftbquests:book')
  p.give('rctmod:trainer_card')
  p.give('5x cobblemon:poke_ball')
  p.give('2x cobblemon:potion')
  p.give('4x safari:taranka')
  server.tell(Text.of('§6✦ На Хортицю прибув новий тренер: §e' + p.username + '§6. Кошовий видав йому паспорт.'))
  p.tell(Text.of('§7Спершу обери стартового покемона (Cobblemon запропонує сам), далі відкривай книгу квестів.'))
})
