package net.igobyjake.deeprosegold.effect;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;

/** Deep Vision (from the potion): echolocation without the armor. Does nothing by itself; client/Echolocation checks for it. */
public class DeepVisionEffect extends MobEffect {
    public DeepVisionEffect() {
        super(MobEffectCategory.BENEFICIAL, 0x2F8F8A);
    }
}
