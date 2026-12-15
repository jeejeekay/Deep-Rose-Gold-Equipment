package net.igobyjake.deeprosegold.client;

import net.minecraft.resources.Identifier;

/**
 * Client only: the worn armor's shine wave (the same as Wither Rose Gold's). The armor has a second layer
 * (equipment/deep_rose_gold.json, texture deep_rose_gold_glint) holding only the glint pixels; it is swapped through
 * deep_rose_gold_glint_0..23.png so a band sweeps across the armor over 2.4 s, once every 8 s (frame 24 is empty).
 * Worn armor textures aren't on a texture atlas, so .mcmeta animation doesn't work for them.
 * NeoForge: IClientItemExtensions in the client class. Fabric: mixin/EquipmentLayerRendererMixin.
 */
public final class ArmorShine {
    private static final int GLINT_FRAMES = 24;
    private static final long GLINT_FRAME_MS = 100;
    private static final long GLINT_CYCLE_MS = 8000;

    private ArmorShine() {}

    /** The glint layer's texture for the current frame; any other texture is returned unchanged. */
    public static Identifier texture(Identifier tex) {
        String path = tex.getPath();
        if (!path.endsWith("deep_rose_gold_glint.png")) return tex;
        long t = System.currentTimeMillis() % GLINT_CYCLE_MS;
        int frame = t < GLINT_FRAMES * GLINT_FRAME_MS ? (int) (t / GLINT_FRAME_MS) : GLINT_FRAMES;
        return Identifier.fromNamespaceAndPath(tex.getNamespace(), path.replace("_glint.png", "_glint_" + frame + ".png"));
    }
}
