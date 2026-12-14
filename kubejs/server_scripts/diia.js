// Дія: після воскресіння — витяг з реєстру смертей з координатами місця загибелі.
PlayerEvents.respawned(event => {
  let p = event.player
  try { if (event.isEndConquered()) return } catch (e) { }
  let last = null
  try { last = p.getLastDeathLocation().orElse(null) } catch (e) { }
  if (!last) return
  let pos = last.pos(), dim = String(last.dimension().location())
  p.tell(Text.of('\n§9§l▣ Дія§r§7 · Витяг з реєстру смертей'))
  p.tell(Text.of('§7Громадянин: §f' + p.username))
  p.tell(Text.of('§7Місце: §fX ' + pos.getX() + '  Y ' + pos.getY() + '  Z ' + pos.getZ() + ' §7(' + dim + ')'))
  p.tell(Text.of('§7   [name:"Тут загинув ' + p.username + '", x:' + pos.getX() + ', y:' + pos.getY() + ', z:' + pos.getZ() + ', dim:' + dim + ']'))
  p.tell(Text.of('§7Статус: §aвідновлений у правах. Речі чекають біля надгробку.\n'))
})
