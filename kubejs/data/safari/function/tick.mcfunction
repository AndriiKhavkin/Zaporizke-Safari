# ТЦК (кріпер) перевіряє документи у тих, до кого підійшов
execute as @e[type=minecraft:creeper,tag=!safari.tck_done] at @s if entity @a[distance=..4,gamemode=survival] run function safari:tck/check
scoreboard players remove @e[tag=safari.tck_wait] safari.tmp 1
execute as @e[tag=safari.tck_wait,scores={safari.tmp=..0}] run function safari:tck/release
