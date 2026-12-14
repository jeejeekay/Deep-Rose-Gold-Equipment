package net.igobyjake.deeprosegold.effect;

import net.igobyjake.deeprosegold.deeprosegold;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.effect.MobEffect;

public class ModEffects {
    // Shown while wearing the full set (icon: textures/mob_effect/<id>.png).
    public static final Holder<MobEffect> SET_BONUS =
            Registry.registerForHolder(BuiltInRegistries.MOB_EFFECT, SetBonus.EFFECT_ID, new SetBonusEffect());

    public static void registerModEffects() {
        deeprosegold.LOGGER.info("Registering effects for " + deeprosegold.MOD_ID);
    }
}
