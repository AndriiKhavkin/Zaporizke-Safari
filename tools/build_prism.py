#!/usr/bin/env python3
"""Збирає dist/ZaporizkeSafari.zip — екземпляр Prism Launcher, який при кожному запуску
підтягує збірку з GitHub через packwiz-installer. Запуск: python tools/build_prism.py

Перезбирати і роздавати заново треба лише тоді, коли міняється версія NeoForge:
packwiz-installer оновлює моди й конфіги, а версію завантажувача — ні.
"""
import os, re, urllib.request, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get('GITHUB_REPOSITORY', 'AndriiKhavkin/Zaporizke-Safari')
PACK_URL = f'https://raw.githubusercontent.com/{REPO}/main/pack.toml'
BOOTSTRAP = 'https://github.com/packwiz/packwiz-installer-bootstrap/releases/latest/download/packwiz-installer-bootstrap.jar'

pack = open(os.path.join(ROOT, 'pack.toml'), encoding='utf-8').read()
name = re.search(r'^name\s*=\s*"([^"]+)"', pack, re.M).group(1)
mc = re.search(r'minecraft\s*=\s*"([^"]+)"', pack).group(1)
nf = re.search(r'neoforge\s*=\s*"([^"]+)"', pack).group(1)
if not re.match(r'^\d+\.\d+\.\d+', nf):
    raise SystemExit('У pack.toml ще не визначена версія NeoForge (спершу запусти resolve_mods.py)')

instance_cfg = f'''[General]
ConfigVersion=1.2
InstanceType=OneSix
name={name}
iconKey=zaporizke_safari_icon
OverrideCommands=true
PreLaunchCommand="$INST_JAVA" -jar packwiz-installer-bootstrap.jar {PACK_URL}
OverrideMemory=true
MinMemAlloc=2048
MaxMemAlloc=6144
'''
mmc_pack = f'''{{
    "components": [
        {{ "uid": "net.minecraft", "version": "{mc}", "important": true }},
        {{ "uid": "net.neoforged", "version": "{nf}" }}
    ],
    "formatVersion": 1
}}
'''
req = urllib.request.Request(BOOTSTRAP, headers={'User-Agent': 'Zaporizke-Safari'})
jar = urllib.request.urlopen(req, timeout=60).read()
os.makedirs(os.path.join(ROOT, 'dist'), exist_ok=True)
out = os.path.join(ROOT, 'dist', 'ZaporizkeSafari.zip')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('instance.cfg', instance_cfg)
    z.writestr('mmc-pack.json', mmc_pack)
    z.writestr('minecraft/packwiz-installer-bootstrap.jar', jar)
    z.write(os.path.join(ROOT, 'prism', 'zaporizke_safari_icon.png'), 'zaporizke_safari_icon.png')
print(f'{out}: NeoForge {nf}, {len(jar) // 1024} КБ бутстрапа')
