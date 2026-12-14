tag @s add safari.tck_done
playsound minecraft:entity.villager.ambient hostile @a[distance=..16] ~ ~ ~ 1 0.6
tellraw @a[distance=..12] [{"text":"ТЦК: ","color":"dark_green","bold":true},{"text":"Доброго дня. Документики покажемо?","color":"white","bold":false}]
scoreboard players set #doc safari.tmp 0
# документ — паспорт тренера Січі в інвентарі
execute store success score #doc safari.tmp if entity @p[distance=..5,gamemode=survival,nbt={Inventory:[{id:"safari:pasport_trenera"}]}]
execute if score #doc safari.tmp matches 1 if predicate safari:chance_glitch run return run function safari:tck/glitch
execute if score #doc safari.tmp matches 1 run return run function safari:tck/pass
function safari:tck/fail
