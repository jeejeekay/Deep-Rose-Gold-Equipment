# Deep Rose Gold

A sister mod to [Rose Gold Equipment](https://github.com/jeejeekay/rose-gold-equipment) (**required**), like
[Wither Rose Gold](https://github.com/jeejeekay/wither-rose-gold). Upgrades rose gold tools and armor in the smithing table.

**Initial version:** textures are placeholders (RGE's recoloured), and the recipes marked placeholder are waiting for final ones.

| Item | How you get it |
|---|---|
| Deep Rose Smithing Template | ancient city chests (20%), warden drop (100%). Copy it: template top-middle, sculk below it, 7 cobbled deepslate around (makes 2) *(placeholder)* |
| Deep Rose Gold Ingot | 1 resin clump, 4 echo shard, 4 rose gold ingot, any shape (makes 4) *(placeholder)* |
| Sword, spear, pickaxe, shovel, axe, hoe, helmet, chestplate, leggings, boots | Smithing table: template + rose gold item + ingot |

Stats: diamond mining level, durability, damage, armor and toughness; rose gold's mining speed (10) and enchantability (45).
Repairs with echo shards in an anvil. The spear uses the rose golden spear's timings for now.

**Set bonus: Deep Rosey** (built in, works alongside enchantments):
- **Sonic counter:** when something hurts you (melee or ranged, within 15 blocks), 25% chance it gets a small warden sonic boom back: 6 damage that ignores armor and shields, the warden's beam and sound, and a push. 3 s cooldown.
- **Echolocation** (only you see it): every 5 s you hear the warden's heartbeat and a ring of sculk sparks spreads out from you; each mob within 32 blocks flashes an outline (through walls) when the ring reaches it. Mobs making noise (moving, or using an item like a bow) keep glowing while they do. Outlines are white within 8 blocks and fade to dim grey at 32. Mobs standing still or sneaking make no noise, like for the warden.

## Settings

In game: **Mods -> Deep Rose Gold -> Config** (NeoForge built in; Fabric needs Mod Menu + Cloth Config). Changes apply straight away.

| Setting | Default | |
|---|---|---|
| Sonic Counter Chance | 0.25 | Chance (0-1) that something hitting you gets a sonic boom back. |
| Sonic Counter Damage | 6.0 | Damage of the sonic boom (ignores armor and shields, like the warden's). 2 = one heart. |
| Sonic Counter Cooldown | 60 | Ticks between sonic booms (20 = 1 second). |
| Echolocation | on | Wearing the full set lets you sense mobs through walls: a heartbeat sends out a ring, and noisy mobs glow. |
| Echolocation Only While Sneaking | off | Only sense mobs while sneaking. |
| Echolocation Range | 32.0 | How far (blocks) you sense mobs. |
| Full Glow Distance | 8.0 | Mobs this close (blocks) glow brightest; farther ones fade. |
| Heartbeat Interval | 100 | Ticks between heartbeats (20 = 1 second). |
| Show Deep Rosey Effect | on | Show the 'Deep Rosey' effect while the full set is worn. The bonus works either way. |

## Layout

Same as RGE and WRG: one branch per Minecraft version (`mc/1.21.11`, `mc/26.1`, `mc/26.2`, `mc/26.3`), each with a
`neoforge/` and a `fabric/` folder. To run it from the source, put the matching RGE jar in `<loader>/libs/` (CI builds RGE first).

The code is generated, together with the other sister mod, by `tools/generator/make_sister.py <mod id> <branch>` from the
same-named branches of Wither Rose Gold (build setup) and RGE (textures). Change the generator, not the generated files, while
the mods are still being built together.

