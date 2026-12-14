import sys
sys.path.insert(0,'/home/claude/sister'); from mods import MODS
MOD=sys.argv[1]; m=MODS[MOD]; P=m['prefix']
src = ', '.join(f"{t.split('/')[-1].replace('_',' ')} {'chests' if t.startswith('chests') else 'drop'} ({round(c*100)}%)" for t,c in m['template_sources'])
if MOD=='deeprosegold':
    bonus = '''**Set bonus: Deep Rosey** (built in, works alongside enchantments):
- **Sonic counter:** when something hurts you (melee or ranged, within 15 blocks), 25% chance it gets a small warden sonic boom back: 6 damage that ignores armor and shields, the warden's beam and sound, and a push. 3 s cooldown.
- **Echolocation** (only you see it): every 5 s you hear the warden's heartbeat and a ring of sculk sparks spreads out from you; each mob within 32 blocks flashes an outline (through walls) when the ring reaches it. Mobs making noise (moving, or using an item like a bow) keep glowing while they do. Outlines are white within 8 blocks and fade to dim grey at 32. Mobs standing still or sneaking make no noise, like for the warden.'''
else:
    bonus = '''**Set bonus: Creaking Rosey** (built in, works alongside enchantments):
- **Deflect:** a hit from a mob or player (melee or projectile) has a 25% chance to do no damage at all, with the sound a creaking makes when its heart protects it. 50% while sneaking.'''
cfg = '\n'.join(f"| {name} | {('on' if d else 'off') if t=='bool' else d} | {tip} |" for k,t,d,lo,hi,name,tip in m['configs'])
print(f'''# {m['name']}

A sister mod to [Rose Gold Equipment](https://github.com/jeejeekay/rose-gold-equipment) (**required**), like
[Wither Rose Gold](https://github.com/jeejeekay/wither-rose-gold). Upgrades rose gold tools and armor in the smithing table.

**Initial version:** textures are placeholders (RGE's recoloured), and the recipes marked placeholder are waiting for final ones.

| Item | How you get it |
|---|---|
| {m['name'].replace(' Gold','')} Smithing Template | {src}. Copy it: template top-middle, {m['template_copy']['below'].split(':')[1].replace('_',' ')} below it, 7 {m['template_copy']['around'].split(':')[1].replace('_',' ')} around (makes 2) *(placeholder)* |
| {m['name']} Ingot | {', '.join(sorted(set(f"{m['ingot_recipe'].count(x)} {x.split(':')[1].replace('_',' ')}" for x in m['ingot_recipe'])))}, any shape (makes 4) *(placeholder)* |
| Sword, spear, pickaxe, shovel, axe, hoe, helmet, chestplate, leggings, boots | Smithing table: template + rose gold item + ingot |

Stats: diamond mining level, durability, damage, armor and toughness; rose gold's mining speed (10) and enchantability (45).
Repairs with {m['repair'].split(':')[1].replace('_',' ')}s in an anvil. The spear uses the rose golden spear's timings for now.

{bonus}

## Settings

In game: **Mods -> {m['name']} -> Config** (NeoForge built in; Fabric needs Mod Menu + Cloth Config). Changes apply straight away.

| Setting | Default | |
|---|---|---|
{cfg}

## Layout

Same as RGE and WRG: one branch per Minecraft version (`mc/1.21.11`, `mc/26.1`, `mc/26.2`, `mc/26.3`), each with a
`neoforge/` and a `fabric/` folder. To run it from the source, put the matching RGE jar in `<loader>/libs/` (CI builds RGE first).

The code is generated, together with the other sister mod, by `tools/generator/make_sister.py <mod id> <branch>` from the
same-named branches of Wither Rose Gold (build setup) and RGE (textures). Change the generator, not the generated files, while
the mods are still being built together.
''')
