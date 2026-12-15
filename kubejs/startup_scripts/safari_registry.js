// «Запорізьке сафарі»: козацька кухня, документи тренера і клейноди за квести
StartupEvents.registry('item', event => {
  const dish = (id, name, nutrition, saturation, bowl, extra) => {
    const b = event.create('safari:' + id).displayName(name).food(f => {
      f.nutrition(nutrition).saturation(saturation)
      if (bowl) f.usingConvertsTo(bowl)
      if (extra) extra(f)
    })
    if (bowl) b.maxStackSize(16)
    return b
  }
  // --- кухня
  dish('kulish', 'Козацький куліш', 12, 0.9, 'minecraft:bowl', f => f.effect('minecraft:regeneration', 300, 0, 1.0))
  dish('taranka', 'Тараня з Дніпра', 4, 0.5)
  dish('chereshnia', 'Мелітопольська черешня', 2, 0.3, null, f => f.eatSeconds(0.8))
  dish('kavun', 'Скибка кавуна', 3, 0.4, null, f => f.eatSeconds(0.8).effect('minecraft:fire_resistance', 200, 0, 1.0))
  dish('salamakha', 'Саламаха', 8, 0.7, 'minecraft:bowl', f => f.effect('minecraft:saturation', 20, 0, 1.0))
  dish('kozatskyi_pyrih', 'Пиріг «Січовий»', 9, 0.8)

  // --- документи і нагороди
  event.create('safari:pasport_trenera').displayName('Паспорт тренера Січі').maxStackSize(1).rarity('uncommon')
  const award = (id, name, rarity) => event.create('safari:' + id).displayName(name).maxStackSize(1).rarity(rarity)
  award('hramota_kosha', 'Грамота від кошового', 'common')
  award('kleinod_bunchuk', 'Клейнод «Бунчук»', 'uncommon')
  award('kleinod_pechatka', 'Клейнод «Печатка Коша»', 'rare')
  award('pernach', 'Пернач кошового отамана', 'epic')
  // Археологія: зразок ДНК для лабораторного ритуалу Мьюту
  event.create('safari:zrazok_dnk_mew').displayName('Зразок ДНК Мю').maxStackSize(16).rarity('rare')
  event.create('safari:kvytok_mohyla').displayName('Квиток до могили').maxStackSize(1).rarity('uncommon')
  event.create('safari:zoriana_svichka').displayName('Зоряна свічка').maxStackSize(1).rarity('epic')
})

// Святилище «Кам'яна баба»: біля неї гравці, що стоять AFK, можуть приманити легендарного покемона
StartupEvents.registry('block', event => {
  event.create('safari:kamiana_baba')
    .displayName('Кам\'яна баба')
    .soundType('stone')
    .hardness(4.0).resistance(12.0)
    .requiresTool(true).tagBlock('minecraft:mineable/pickaxe')
    .notSolid().defaultCutout()
    // модель-статуя береться сама: kubejs/assets/safari/textures/block/kamiana_baba.png
})

// Плитка медпункту: підлога сільських медпунктів. Незламна — по ній скрипт впізнає захищену хату.
StartupEvents.registry('block', event => {
  event.create('safari:plytka_medpunktu')
    .displayName('Плитка медпункту')
    .soundType('stone')
    .hardness(-1.0).resistance(3600000.0)
})
