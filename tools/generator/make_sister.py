#!/usr/bin/env python3
"""make_sister.py <mod id> <branch>: (re)builds one branch of an RGE sister mod from the same-named
WRG branch (build setup) and RGE branch (textures), into /home/claude/<repo>."""
import colorsys, io, json, os, re, shutil, subprocess, sys
sys.path[:0] = ['/home/claude/sister', '/home/claude/sister/tpl']
from mods import MODS, TOOLS, ARMOR, TOOL_TAGS
import common, configs, loader, tests
from PIL import Image
sys.path.insert(0, '/home/claude/sister')
import retex

MOD, BR = sys.argv[1], sys.argv[2]
m = MODS[MOD]; P = m['prefix']; U = P.upper(); Mod = m['short']
MAT = m['name'].replace(' Equipment', '')   # the material: 'Deep Rose Gold' (item names), the mod is '... Equipment'
KIND = 'deep' if MOD == 'deeprosegold' else 'creaking'
WRG = '/home/claude/wither-rose-gold'; RGE = '/home/claude/rose-gold-equipment'
OUT = f'/home/claude/{m["repo"]}'
def git(repo, *a): return subprocess.run(['git', '-C', repo, *a], capture_output=True, check=True).stdout
def show(repo, path): return git(repo, 'show', f'origin/{BR}:{path}')
def ls(repo, prefix=''): return git(repo, 'ls-tree', '-r', '--name-only', f'origin/{BR}', *(['--', prefix] if prefix else [])).decode().split()
def w(path, data):
    p = os.path.join(OUT, path); os.makedirs(os.path.dirname(p), exist_ok=True)
    if isinstance(data, str): data = data.encode()
    open(p, 'wb').write(data)
def sub(s):  # WRG names -> this mod
    for a, b in [('witherrosegold', MOD), ('Wither Rose Gold', m['name']), ('wither-rose-gold', m['repo']),
                 ('WitherRoseGold', m['name'].replace(' ', '')), ('wither_rose', P), ('WITHER_ROSE', U)]:
        s = s.replace(a, b)
    return s
def fill(t):
    for a, b in [('@@MOD@@', MOD), ('@@Mod@@', Mod), ('@@NAME@@', m['name']), ('@@NAME_LC@@', m['name'].lower()),
                 ('@@PREFIX@@', P), ('@@UPPER@@', U), ('@@EFFECT@@', m['effect']), ('@@EFFECT_NAME@@', m['effect_name']),
                 ('@@EFFECT_COLOR@@', m['effect_color'])]:
        t = t.replace(a, b)
    return t

# ---- fresh worktree for this branch (keeps .git)
if not os.path.isdir(OUT + '/.git'):
    os.makedirs(OUT); subprocess.run(['git', 'init', '-q', '-b', BR, OUT], check=True)
    git(OUT, 'config', 'user.name', 'IGoByJake'); git(OUT, 'config', 'user.email', 'jacob.moroso.aero@gmail.com')
cur = subprocess.run(['git', '-C', OUT, 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True).stdout.decode().strip()
if cur != BR:
    if subprocess.run(['git', '-C', OUT, 'rev-parse', '--verify', BR], capture_output=True).returncode == 0:
        git(OUT, 'checkout', '-q', BR)
    else:
        git(OUT, 'checkout', '-q', '--orphan', BR)
for f in os.listdir(OUT):
    if f != '.git': shutil.rmtree(os.path.join(OUT, f)) if os.path.isdir(os.path.join(OUT, f)) else os.remove(os.path.join(OUT, f))

# ---- build setup copied from WRG (renamed)
for f in ls(WRG):
    keep = f.startswith('.github/') or f in ('tools/make_arena.py',) or re.match(r'(neoforge|fabric)/(build\.gradle|gradle\.properties|settings\.gradle|gradlew(\.bat)?|gradle/.*|\.gitignore|\.gitattributes|libs/README\.txt)$', f) \
        or f.endswith('structure/arena.nbt') or f == 'neoforge/src/main/resources/META-INF/neoforge.mods.toml' or f.endswith('fabric.mod.json')
    if not keep: continue
    data = show(WRG, f)
    if not f.endswith(('.jar', '.nbt')): data = sub(data.decode()).encode()
    w(sub(f), data)
# version 1.0.0 + description
for L in ['neoforge', 'fabric']:
    p = f'{OUT}/{L}/gradle.properties'; s = open(p).read()
    s = re.sub(r'mod_version=.*', 'mod_version=1.0.0', s)
    s = re.sub(r'mod_description=.*', 'mod_description=' + m['desc'], s)
    s = s.replace("Wither Rose Gold upgrades", f"{m['name']} upgrades")
    open(p, 'w').write(s)
# NeoForge: mixins (Deep Rose Gold only)
if KIND == 'deep':
    p = f'{OUT}/neoforge/src/main/resources/META-INF/neoforge.mods.toml'; s = open(p).read()
    s += f'\n# Client-only mixin that draws the echolocation outlines.\n[[mixins]]\n    config="{MOD}.mixins.json"\n'
    open(p, 'w').write(s)
# fabric.mod.json
p = f'{OUT}/fabric/src/main/resources/fabric.mod.json'; d = json.load(open(p))
d['description'] = m['desc']
if KIND == 'deep':
    d['entrypoints']['client'] = [f'net.igobyjake.{MOD}.{MOD}client']; d['mixins'] = [f'{MOD}.mixins.json']
else:
    d['entrypoints']['client'] = [f'net.igobyjake.{MOD}.{MOD}client']; d['mixins'] = [f'{MOD}.mixins.json']
open(p, 'w').write(json.dumps(d, indent=2) + '\n')
# workflow: also check the client mixin targets exist (they only matter on a real client)
p = f'{OUT}/.github/workflows/build.yml'; s = open(p).read()
s = s.replace('# Wither Rose Gold needs', f"# {m['name']} needs")
if KIND == 'deep':
    s = s.replace('      - name: GameTests', '''      - name: Check client mixin targets
        # mixin/EntityGlowMixin hooks these Entity methods; a missing one would only crash a real client.
        run: |
          jar=$(find ~/.gradle . -name "*.jar" 2>/dev/null | grep -iE "minecraft|neoforge-.*-merged|client" | while read j; do unzip -l "$j" 2>/dev/null | grep -q "net/minecraft/world/entity/Entity.class" && echo "$j" && break; done | head -1)
          echo "Minecraft jar: $jar"
          sig=$(javap -p -cp "$jar" net.minecraft.world.entity.Entity)
          for mth in "boolean isCurrentlyGlowing()" "int getTeamColor()"; do
            echo "$sig" | grep -q "$mth" || { echo "::error title=mixin target missing::Entity.$mth not found"; exit 1; }
          done
          echo "::notice title=mixin targets::Entity.isCurrentlyGlowing and Entity.getTeamColor found"

      - name: GameTests''')
open(p, 'w').write(s)

# ---- Java
pkg = lambda L, sub_: f'{L}/src/main/java/net/igobyjake/{MOD}/{sub_}'
util_import = [l for l in show(WRG, 'neoforge/src/main/java/net/igobyjake/witherrosegold/item/ModArmorMaterials.java').decode().splitlines() if l.startswith('import') and l.endswith('.Util;')][0]
cfg_type = re.search(r'ModConfig\.Type\.(\w+)', show(WRG, 'neoforge/src/main/java/net/igobyjake/witherrosegold/config/ModConfigs.java').decode()).group(1)
cfg_file = f'config/{MOD}-{"local" if cfg_type == "LOCAL" else "common"}.toml'
for L in ['neoforge', 'fabric']:
    w(pkg(L, 'util/ModTags.java'), fill(common.TAGS))
    w(pkg(L, 'item/ModToolTiers.java'), fill(common.TOOL_TIERS))
    w(pkg(L, 'item/ModArmorMaterials.java'), fill(common.ARMOR_MATERIALS).replace('@@UTIL_IMPORT@@', util_import))
    w(pkg(L, 'effect/SetBonusEffect.java'), fill(common.EFFECT))
    w(pkg(L, 'effect/SetBonus.java'), fill(common.SET_BONUS))
    w(pkg(L, f'config/{Mod}Config.java'), configs.values_class(m, MOD, Mod))
    w(pkg(L, 'item/ModItems.java'), loader.mod_items(L, m, MOD, P, U, BR))
    w(pkg(L, 'client/ArmorShine.java'), fill(common.ARMOR_SHINE))
    w(pkg(L, 'client/PulloutShine.java'), fill(common.PULLOUT))
    # mixins: NeoForge only needs the echolocation one (Deep); Fabric also does the armor shine with one
    client_mixins = (['EntityGlowMixin'] if KIND == 'deep' else []) + (['EquipmentLayerRendererMixin'] if L == 'fabric' else [])
    if client_mixins:
        w(f'{L}/src/main/resources/{MOD}.mixins.json', json.dumps({
            "required": True, "package": f"net.igobyjake.{MOD}.mixin", "compatibilityLevel": "JAVA_21",
            "mixins": [], "client": client_mixins, "injectors": {"defaultRequire": 1}}, indent=2) + '\n')
    PT = m['potion']
    w(pkg(L, f"effect/{PT['cls']}.java"), fill(common.POTION_EFFECT).replace('@@PNAME@@', PT['name']).replace('@@PDOC@@', PT['doc']).replace('@@PCLS@@', PT['cls']).replace('@@PCOLOR@@', PT['color']))
    if L == 'fabric':
        w(pkg(L, 'mixin/EquipmentLayerRendererMixin.java'),
          fill(common.SHINE_MIXIN).replace('@@GLINT@@', fill(common.SHINE_MIXIN_GLINT) if BR == 'mc/26.3' else ''))
    if KIND == 'deep':
        w(pkg(L, 'effect/SonicCounter.java'), fill(common.SONIC))
        w(pkg(L, 'client/Echolocation.java'), fill(common.ECHO))
        w(pkg(L, 'mixin/EntityGlowMixin.java'), fill(common.GLOW_MIXIN))
    else:
        w(pkg(L, 'effect/Deflect.java'), fill(common.DEFLECT))
        w(pkg(L, 'client/SneakCreak.java'), fill(common.SNEAK_CREAK))
w(pkg('neoforge', 'config/ModConfigs.java'), configs.neo_configs(m, MOD, Mod, cfg_type, cfg_file))
w(pkg('neoforge', 'item/ModCreativeModeTabs.java'), loader.neo_tabs(m, MOD, U))
w(pkg('neoforge', 'effect/ModEffects.java'), loader.neo_effects(MOD, m['potion']))
w(pkg('neoforge', f'{MOD}.java'), loader.neo_main(m, MOD, KIND, cfg_file, BR))
w(pkg('neoforge', f'{MOD}client.java'), loader.neo_client(m, MOD, KIND))
w(pkg('fabric', 'config/ConfigFile.java'), configs.fabric_configfile(m, MOD, Mod))
w(pkg('fabric', 'config/ClothConfigScreen.java'), configs.cloth(m, MOD, Mod))
w(pkg('fabric', 'config/ModMenuIntegration.java'), configs.modmenu(m, MOD))
w(pkg('fabric', 'item/ModItemGroups.java'), loader.fabric_groups(m, MOD, U, show(WRG, 'fabric/src/main/java/net/igobyjake/witherrosegold/item/ModItemGroups.java').decode()))
w(pkg('fabric', 'effect/ModEffects.java'), loader.fabric_effects(MOD, m['potion']))
w(pkg('fabric', f'{MOD}.java'), loader.fabric_main(m, MOD, U, KIND, m['template_sources'], BR))
w(pkg('fabric', f'{MOD}client.java'), loader.fabric_client(m, MOD, KIND))
# GameTests
src, names = tests.checks(m, MOD, Mod, P, KIND, BR)
TN = m['name'].replace(' ', '')
for L in ['neoforge', 'fabric']:
    w(f'{L}/src/gametest/java/net/igobyjake/{MOD}/gametest/{Mod}Checks.java', src)
w(f'neoforge/src/gametest/java/net/igobyjake/{MOD}/gametest/{Mod}GameTests.java', tests.neo_wrapper(MOD, Mod, names))
w(f'fabric/src/gametest/java/net/igobyjake/{MOD}/gametest/{Mod}GameTests.java', tests.fabric_wrapper(MOD, Mod, names))
for n in names:
    arena = n != 'showcaseLoads'
    w(f'neoforge/src/gametest/resources/data/{MOD}/test_instance/{tests.snake(n)}.json', json.dumps({
        "type": "minecraft:function", "environment": "minecraft:default", "function": f"{MOD}:{tests.snake(n)}",
        "max_ticks": 100 if arena else 20, "required": True, "setup_ticks": 0,
        "structure": f"{MOD}:arena" if arena else "minecraft:empty"}, indent=2) + '\n')
p = f'{OUT}/fabric/src/gametest/resources/fabric.mod.json'
if os.path.exists(p):
    d = json.load(open(p)); d['entrypoints']['fabric-gametest'] = [f'net.igobyjake.{MOD}.gametest.{Mod}GameTests']
    d['name'] = m['name'] + ' GameTests'; open(p, 'w').write(json.dumps(d, indent=2) + '\n')

# ---- resources (same on both loaders)
VAN = '/home/claude/vanilla/assets/minecraft/textures'   # vanilla 26.3 textures (shading source for worn armor)
# Texture look (Jake picked saturation 85%, lightness +10 for both on 2026-12-15). Jake's hand-edited PNGs in
# <PC>\<mod folder>\textures override these at build time (apply-textures.ps1).
T = dict(ramp=MOD, sat=0.85, light=0.10, outline=0.30, rge_outline=0.0) | m.get('tex', {})
def recolor(png, wood=False):
    src = io.BytesIO(png); out = io.BytesIO()
    retex.recolor_item(T['ramp'], src, out, keep_wood=wood, sat_mul=T['sat'], light_add=T['light'], outline=T['outline'], rge_outline=T['rge_outline']); return out.getvalue()
def recolor_worn(png, layer):
    out = io.BytesIO(); retex.recolor_worn(T['ramp'], f'{VAN}/entity/equipment/{layer}/gold.png', io.BytesIO(png), out, T['sat'], T['light']); return out.getvalue()
RT = 'neoforge/src/main/resources/assets/rosegoldequipment/textures'
for L in ['neoforge', 'fabric']:
    R = f'{L}/src/main/resources'
    A = f'{R}/assets/{MOD}'; D = f'{R}/data/{MOD}'
    # textures
    w(f'{A}/textures/item/{P}_gold_ingot.png', recolor(show(RGE, f'{RT}/item/rose_gold_ingot.png')))
    for piece in TOOLS + ARMOR + ['spear', 'spear_in_hand']:
        w(f'{A}/textures/item/{P}_golden_{piece}.png', recolor(show(RGE, f'{RT}/item/rose_golden_{piece}.png'), wood=piece.startswith('spear')))
    layers = sorted({f.split('/')[-2] for f in ls(RGE, f'{RT}/entity/equipment/') if f.split('/')[-2].startswith('humanoid')})
    for layer in layers:
        worn = recolor_worn(show(RGE, f'{RT}/entity/equipment/{layer}/rose_gold.png'), layer)
        w(f'{A}/textures/entity/equipment/{layer}/{P}_gold.png', worn)
        # shine wave frames (client/ArmorShine), made from the worn texture
        for i, im in enumerate(retex.glint_frames(Image.open(io.BytesIO(worn)), m['glint'])):
            b_ = io.BytesIO(); im.save(b_, 'PNG'); w(f'{A}/textures/entity/equipment/{layer}/{P}_gold_glint_{i}.png', b_.getvalue())
            if i == 0: w(f'{A}/textures/entity/equipment/{layer}/{P}_gold_glint.png', b_.getvalue())
    # Horse and nautilus armor: vanilla gold's shading on the ramp where RGE recoloured it; cloth and straps kept.
    for kind in ['horse', 'nautilus']:
        for vsrc, rsrc, dstp, lo in [(f'item/golden_{kind}_armor.png', f'item/rose_golden_{kind}_armor.png', f'item/{P}_golden_{kind}_armor.png', 0.12),
                                     (f'entity/equipment/{kind}_body/gold.png', f'entity/equipment/{kind}_body/rose_gold.png', f'entity/equipment/{kind}_body/{P}_gold.png', 0.30)]:
            o_ = io.BytesIO(); retex.recolor_mount(T['ramp'], f'{VAN}/{vsrc}', io.BytesIO(show(RGE, f'{RT}/{rsrc}')), o_, T['sat'], T['light'], lo); w(f'{A}/textures/{dstp}', o_.getvalue())
    icon = Image.open(io.BytesIO(recolor(show(RGE, f'{RT}/item/rose_gold_ingot.png')))).convert('RGBA')
    eff = Image.new('RGBA', (18, 18), (0, 0, 0, 0)); eff.alpha_composite(icon, (1, 1)); b = io.BytesIO(); eff.save(b, 'PNG')
    custom = f'/home/claude/sister/assets/{m["effect"]}_effect.png'   # Jake 2026-12-15: Deepsight = the original teal eye, Creaky = the orange shield (same as the Creaking potion icon; Jake preferred it to a creaking face)
    w(f'{A}/textures/mob_effect/{m["effect"]}.png', open(custom, 'rb').read() if os.path.exists(custom) else b.getvalue())
    w(f'{A}/equipment/{P}_gold.json', json.dumps({"layers": {l: [{"texture": f"{MOD}:{P}_gold"}, {"texture": f"{MOD}:{P}_gold_glint"}] for l in layers}
        | {f'{k}_body': [{"texture": f"{MOD}:{P}_gold"}] for k in ['horse', 'nautilus']}}, indent=2) + '\n')
    # item models: copy WRG's (trim-aware armor, spear) and rename
    WA = f'{L}/src/main/resources/assets/witherrosegold'
    for f in ls(WRG, f'{WA}/items/') + ls(WRG, f'{WA}/models/item/'):
        base = f.split('/')[-1]
        if 'smithing_template' in base or 'piezoshard' in base: continue
        w(f'{A}/{f.split(WA + "/")[1]}'.replace('wither_rose', P), sub(show(WRG, f).decode()))
    # Template texture: Jake's space-suit-sealing template shape in the mod's colours (sister/assets/).
    w(f'{A}/textures/item/{P}_smithing_template.png', open(f'/home/claude/sister/assets/{P}_smithing_template.png', 'rb').read())
    w(f'{A}/models/item/{P}_smithing_template.json', json.dumps({"parent": "minecraft:item/generated", "textures": {"layer0": f"{MOD}:item/{P}_smithing_template"}}, indent=2) + '\n')
    w(f'{A}/items/{P}_smithing_template.json', json.dumps({"model": {"type": "minecraft:model", "model": f"{MOD}:item/{P}_smithing_template"}}, indent=2) + '\n')
    # lang
    lang = {f"itemgroup.{MOD}.{P}_gold_group": m['name'],
            f"item.{MOD}.{P}_gold_ingot": f"{m['word']} Rose Ingot",
            f"item.{MOD}.{P}_smithing_template": f"{m['word']} Rose Smithing Template",
            f"effect.{MOD}.{m['effect']}": m['effect_name'],
            f"effect.{MOD}.{m['effect']}.description": m['effect_desc'],
            f"item.{MOD}.armor.set_bonus": f"Set Bonus: {m['effect_name']}",
            f"{MOD}.configuration.title": f"{m['name']} Settings",
            f"{MOD}.configuration.section.{MOD}.common.toml": f"{m['name']} Settings",
            f"{MOD}.configuration.section.{MOD}.common.toml.title": f"{m['name']} Settings",
            f"{MOD}.configuration.section.{MOD}.local.toml": f"{m['name']} Settings",
            f"{MOD}.configuration.section.{MOD}.local.toml.title": f"{m['name']} Settings"}
    for t in TOOLS + ['spear'] + ARMOR:
        lang[f"item.{MOD}.{P}_golden_{t}"] = f"{m['word']} Rose {t.capitalize()}"   # Jake 2026-12-15: "Creaky Rose Sword", "Deep Rose Ingot"
    for k in ['horse', 'nautilus']: lang[f"item.{MOD}.{P}_golden_{k}_armor"] = f"{m['word']} Rose {k.capitalize()} Armor"
    PT = m['potion']; pid, pn = PT['id'], PT['name']
    lang.update({f"effect.{MOD}.{pid}": pn,
                 f"effect.{MOD}.{pid}.description": PT['desc'],
                 f"item.minecraft.potion.effect.{pid}": f"Potion of {pn}",
                 f"item.minecraft.splash_potion.effect.{pid}": f"Splash Potion of {pn}",
                 f"item.minecraft.lingering_potion.effect.{pid}": f"Lingering Potion of {pn}",
                 f"item.minecraft.tipped_arrow.effect.{pid}": f"Arrow of {pn}"})
    # effect icon: a vanilla effect icon in the mod's colours
    icon = Image.open(f"{VAN}/mob_effect/{PT['icon']}.png").convert('RGBA'); b = io.BytesIO(); icon.save(b, 'PNG')
    out = io.BytesIO(); retex.recolor_item(T['ramp'], io.BytesIO(b.getvalue()), out, sat_mul=T['sat'], light_add=T['light'], outline=T['outline']); w(f'{A}/textures/mob_effect/{pid}.png', out.getvalue())
    if BR == 'mc/26.3':   # 26.3: brewing is data-driven (one recipe per bottle kind)
        def brew(name, inp_item, inp_potion, reagent, out_item, out_potion):
            w(f'{D}/recipe/brewing/{name}.json', json.dumps({"type": "minecraft:brewing",
                "input": {"item": inp_item, "potion_contents": {"potions": inp_potion}},
                "output": {"components": {"minecraft:potion_contents": {"potion": out_potion}}, "id": out_item},
                "reagent": {"item": reagent}}, indent=2) + '\n')
        dv, ldv = f'{MOD}:{pid}', f'{MOD}:long_{pid}'
        for b_ in ['potion', 'splash_potion', 'lingering_potion']:
            brew(f"{b_}_awkward_{PT['reagent']}", f'minecraft:{b_}', 'minecraft:awkward', f"minecraft:{PT['reagent']}", f'minecraft:{b_}', dv)
            brew(f'{b_}_{pid}_redstone', f'minecraft:{b_}', dv, 'minecraft:redstone', f'minecraft:{b_}', ldv)
        for p_ in [dv, ldv]:
            n_ = p_.split(':')[1]
            brew(f'potion_{n_}_gunpowder', 'minecraft:potion', p_, 'minecraft:gunpowder', 'minecraft:splash_potion', p_)
            brew(f'splash_potion_{n_}_dragon_breath', 'minecraft:splash_potion', p_, 'minecraft:dragon_breath', 'minecraft:lingering_potion', p_)
    for k, t, dflt, lo, hi, name, tip in m['configs']:
        lang[f"{MOD}.configuration.{k}"] = name; lang[f"{MOD}.configuration.{k}.tooltip"] = tip
    w(f'{A}/lang/en_us.json', json.dumps(lang, indent=2, ensure_ascii=False) + '\n')
    # recipes
    I = lambda n: f'{MOD}:{n}'
    tc = m['template_copy']
    w(f'{D}/recipe/{P}_smithing_template.json', json.dumps({"type": "minecraft:crafting_shaped",
        "key": {"A": tc['around'], "C": tc['below'], "T": I(f'{P}_smithing_template')},
        "pattern": ["ATA", "ACA", "AAA"], "result": {"count": 2, "id": I(f'{P}_smithing_template')}}, indent=2) + '\n')
    w(f'{D}/recipe/{P}_gold_ingot.json', json.dumps({"type": "minecraft:crafting_shapeless",
        "ingredients": m['ingot_recipe'], "result": {"count": m['ingot_count'], "id": I(f'{P}_gold_ingot')}}, indent=2) + '\n')
    for t in TOOLS + ['spear'] + ARMOR + ['horse_armor', 'nautilus_armor']:
        w(f'{D}/recipe/{P}_golden_{t}_smithing.json', json.dumps({"type": "minecraft:smithing_transform",
            "addition": I(f'{P}_gold_ingot'), "base": f"rosegoldequipment:rose_golden_{t}",
            "result": {"id": I(f'{P}_golden_{t}')}, "template": I(f'{P}_smithing_template')}, indent=2) + '\n')
    # tags
    w(f'{D}/tags/item/{P}_gold_repairable.json', json.dumps({"values": [m['repair']]}, indent=2) + '\n')
    w(f'{D}/tags/item/{P}_gold_armor.json', json.dumps({"values": [I(f'{P}_golden_{a}') for a in ARMOR]}, indent=2) + '\n')
    w(f'{D}/tags/item/{P}_gold_mount_armor.json', json.dumps({"values": [I(f'{P}_golden_horse_armor'), I(f'{P}_golden_nautilus_armor')]}, indent=2) + '\n')
    for t, tag in TOOL_TAGS.items():
        w(f'{R}/data/minecraft/tags/item/{tag}.json', json.dumps({"values": [I(f'{P}_golden_{t}')]}, indent=2) + '\n')
    # showcase
    lines = [f"# Gives every {m['name']} item and builds an armor stand wearing the full set.",
             f"# Run in a creative test world: /function {MOD}:showcase"]
    for n in [f'{P}_gold_ingot', f'{P}_smithing_template'] + [f'{P}_golden_{t}' for t in TOOLS + ['spear'] + ARMOR + ['horse_armor', 'nautilus_armor']]:
        lines.append(f"give @s {MOD}:{n}")
    slots = {"helmet": "head", "chestplate": "chest", "leggings": "legs", "boots": "feet"}
    eq = ",".join(f'{s}:{{id:"{MOD}:{P}_golden_{a}",count:1}}' for a, s in slots.items())
    lines.append(f'summon minecraft:armor_stand ~2 ~ ~ {{ShowArms:1b,equipment:{{{eq},mainhand:{{id:"{MOD}:{P}_golden_pickaxe",count:1}}}}}}')
    w(f'{D}/function/showcase.mcfunction', '\n'.join(lines) + '\n')
# NeoForge loot: global loot modifiers (Fabric does it in code)
NR = f'neoforge/src/main/resources/data'
entries = []
for t, ch in m['template_sources']:
    name = t.split('/')[-1] + '_template'
    pool = {"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{MOD}:{P}_smithing_template", "weight": round(ch * 100)}]}
    if ch < 1: pool['entries'].append({"type": "minecraft:empty", "weight": 100 - round(ch * 100)})
    w(f'{NR}/{MOD}/loot_table/bonus/{name}.json', json.dumps({"pools": [pool]}, indent=2) + '\n')
    target = {"loot_table_id": f"minecraft:{t}"}
    if BR == 'mc/26.3': mod_ = {"type": "neoforge:add_table", "condition": {"type": "neoforge:loot_table_id", **target}}
    else: mod_ = {"type": "neoforge:add_table", "conditions": [{"condition": "neoforge:loot_table_id", **target}]}
    mod_['table'] = f"{MOD}:bonus/{name}"
    w(f'{NR}/{MOD}/loot_modifiers/{name}.json', json.dumps(mod_, indent=2) + '\n')
    entries.append(f'{MOD}:{name}')
if BR == 'mc/1.21.11':
    w(f'{NR}/neoforge/loot_modifiers/global_loot_modifiers.json', json.dumps({"replace": False, "entries": entries}, indent=2) + '\n')
print(MOD, BR, 'written')

# ---- Tools' pull-out shine: frames, frame models and range_dispatch item definitions (pullout.py)
import pullout
for L in ['neoforge', 'fabric']:
    pullout.apply(f'{OUT}/{L}/src/main/resources/assets/{MOD}', MOD, f'{P}_golden', m['glint'])
