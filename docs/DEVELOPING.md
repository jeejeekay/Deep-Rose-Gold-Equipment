# Developing Deep Rose Gold Equipment

Same layout as RGE and Wither Rose Gold: one branch per Minecraft version (`mc/1.21.11`, `mc/26.1`, `mc/26.2`,
`mc/26.3`), each with a `neoforge/` and a `fabric/` folder. To run it from the source, put the matching RGE jar in
`<loader>/libs/` (`update-and-build-all.ps1` does it; CI builds RGE from the same-named branch).

The code is generated, together with the other sister mod, by `tools/generator/make_sister.py <mod id> <branch>`
from the same-named branches of Wither Rose Gold (build setup) and RGE (textures). Change the generator, not the
generated files, while the mods are still being built together.

Textures: `tools/generator/retex.py`. Items take RGE's icons and map their tones onto the mod's colour ramp
(`RAMPS`); the worn armor uses vanilla gold's shading in RGE's armor shape.

Automated in-game tests run on every push (GitHub -> Actions); `gradlew runGameTestServer` runs them locally.
