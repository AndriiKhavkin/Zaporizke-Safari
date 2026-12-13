// Версія збірки: показується при вході. Міняй тут і в назві книги квестів при кожному оновленні.
const SAFARI_VERSION = '0.1'
// ЛИШЕ зміни останнього патча (повна історія — CHANGELOG.txt)
const SAFARI_NEWS = [
  'Перший запуск! Cobblemon, Create, книга квестів «Запорізьке сафарі»',
  'Новачкам — паспорт тренера і стартовий набір',
  'Вечорниці: після заходу сонця збирайтеся біля багаття'
]
PlayerEvents.loggedIn(event => {
  let p = event.player
  p.tell(Text.of('§6§lЗапорізьке сафарі §ev' + SAFARI_VERSION + '§r§7 — що нового:'))
  SAFARI_NEWS.forEach(n => p.tell(Text.of('§7 • ' + n)))
})
