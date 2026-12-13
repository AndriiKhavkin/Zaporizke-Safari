// ПКМ паспортом тренера — показує «документ». УВАГА: event.cancel() зупиняє скрипт, тож лише в кінці!
const SAFARI_ZVANNIA = [
  [0, 'Джура'], [3, 'Козак-новобранець'], [10, 'Реєстровий козак'],
  [25, 'Курінний отаман'], [50, 'Полковник'], [100, 'Кошовий отаман']
]
function safariZvannia(days) {
  let z = SAFARI_ZVANNIA[0][1]
  SAFARI_ZVANNIA.forEach(r => { if (days >= r[0]) z = r[1] })
  return z
}
ItemEvents.rightClicked('safari:pasport_trenera', event => {
  let p = event.player, server = event.server
  if (!p.persistentData.contains('safari_pasport_day')) {
    p.persistentData.putInt('safari_pasport_day', Math.floor(server.getLevel('minecraft:overworld').getDayTime() / 24000) + 1)
  }
  let issued = p.persistentData.getInt('safari_pasport_day')
  let today = Math.floor(server.getLevel('minecraft:overworld').getDayTime() / 24000) + 1
  let days = Math.max(0, today - issued)
  let vechornytsi = p.persistentData.getInt('safari_vechornytsi')
  p.tell(Text.of('§6§l══ ПАСПОРТ ТРЕНЕРА СІЧІ ══'))
  p.tell(Text.of('§7Пред\'явник: §f' + p.username))
  p.tell(Text.of('§7Виданий: §fдень ' + issued + ' §7· На Січі: §f' + days + ' дн.'))
  p.tell(Text.of('§7Звання: §e' + safariZvannia(days)))
  p.tell(Text.of('§7Вечорниць відвідано: §f' + vechornytsi))
  p.tell(Text.of('§8Печатка Коша. Підробка карається чисткою покебольних стоків.'))
  event.cancel()
})
