"""readme.py <mod id> <out dir>: writes README.md (short, for players) and docs/DEVELOPING.md."""
import os, sys
sys.path.insert(0, '/home/claude/sister'); from mods import MODS
MOD, OUT = sys.argv[1], sys.argv[2]; m = MODS[MOD]
if MOD == 'deeprosegold':
    where = 'ancient city chests, and every warden drops one'
    bonus = '''- **Full set: Deepsight**
  - *Sonic counter:* things that hurt you sometimes get a small warden sonic boom back.
  - *Echolocation:* mobs making noise glow through walls. Sneak to send out a heartbeat that outlines every mob nearby.
- **Potion of Deep Vision:** awkward potion + echo shard. Echolocation without the armor (3:00, or 8:00 with redstone).'''
else:
    where = 'woodland mansion chests'
    bonus = '''- **Full set: Creaky:** hits from mobs and players sometimes do no damage at all, more often while sneaking.
- **Potion of Creaking:** awkward potion + resin brick. The deflect without the armor (3:00, or 8:00 with redstone).'''

mount = "- **Horse and nautilus armor:** on a mount, that one piece gives the mount and its rider the set bonus."
if 'Deepsight' in bonus:
    mount += " While it is being ridden, players within 16 blocks share the echolocation."
readme = f'''# {m['name']}

A sister mod to [Rose Gold Equipment](https://github.com/jeejeekay/rose-gold-equipment), which must be installed too.
Upgrade rose gold tools and armor to {m['name'].replace(' Equipment', '').lower()} in a smithing table.

- **Smithing template:** found in {where}.
- **Tools and armor:** diamond strength with rose gold's mining speed and enchantability.
{bonus}
{mount}

Recipes are in JEI / EMI. Settings: Mods -> {m['name']} -> Config (Fabric needs Mod Menu + Cloth Config).

Minecraft 1.21.11, 26.1, 26.2 and 26.3, on NeoForge and Fabric.
Working on the code: [docs/DEVELOPING.md](docs/DEVELOPING.md).
'''

dev = f'''# Developing {m['name']}

Same layout as RGE and Wither Rose Gold: one branch per Minecraft version (`mc/1.21.11`, `mc/26.1`, `mc/26.2`,
`mc/26.3`), each with a `neoforge/` and a `fabric/` folder. To run it from the source, put the matching RGE jar in
`<loader>/libs/` (`update-and-build-all.ps1` does it; CI builds RGE from the same-named branch).

The code is generated, together with the other sister mod, by `tools/generator/make_sister.py <mod id> <branch>`
from the same-named branches of Wither Rose Gold (build setup) and RGE (textures). Change the generator, not the
generated files, while the mods are still being built together.

Textures: `tools/generator/retex.py`. Items take RGE's icons and map their tones onto the mod's colour ramp
(`RAMPS`); the worn armor uses vanilla gold's shading in RGE's armor shape.

Automated in-game tests run on every push (GitHub -> Actions); `gradlew runGameTestServer` runs them locally.
'''
open(os.path.join(OUT, 'README.md'), 'w').write(readme)
os.makedirs(os.path.join(OUT, 'docs'), exist_ok=True)
open(os.path.join(OUT, 'docs', 'DEVELOPING.md'), 'w').write(dev)
