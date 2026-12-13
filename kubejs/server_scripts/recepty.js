// Рецепти нашої кухні та нагород. Лише ванільні й Cobblemon-предмети, щоб нічого не зламалось без аддонів.
ServerEvents.recipes(event => {
  event.shapeless('safari:kulish', ['minecraft:bowl', 'minecraft:wheat', 'minecraft:porkchop', 'minecraft:carrot', 'minecraft:baked_potato'])
  event.smoking('safari:taranka', 'minecraft:cod')
  event.smoking('safari:taranka', 'minecraft:salmon')
  event.shapeless('4x safari:chereshnia', ['minecraft:cherry_leaves', 'minecraft:sweet_berries'])
  event.shapeless('4x safari:kavun', ['minecraft:melon'])
  event.shapeless('safari:salamakha', ['minecraft:bowl', 'minecraft:bread', 'minecraft:wheat', 'minecraft:brown_mushroom'])
  event.shaped('2x safari:kozatskyi_pyrih', ['CCC', 'WEW'], { C: 'safari:chereshnia', W: 'minecraft:wheat', E: 'minecraft:egg' })
  // новий паспорт, якщо старий загубився
  event.shapeless('safari:pasport_trenera', ['minecraft:paper', 'minecraft:paper', 'minecraft:blue_dye', 'minecraft:yellow_dye', 'cobblemon:poke_ball'])
})
