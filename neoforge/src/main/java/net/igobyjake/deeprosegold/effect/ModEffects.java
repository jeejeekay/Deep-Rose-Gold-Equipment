package net.igobyjake.deeprosegold.effect;

import net.igobyjake.deeprosegold.deeprosegold;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.effect.MobEffect;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

public class ModEffects {
    public static final DeferredRegister<MobEffect> MOB_EFFECTS = DeferredRegister.create(Registries.MOB_EFFECT, deeprosegold.MOD_ID);

    // Shown while wearing the full set (icon: textures/mob_effect/<id>.png).
    public static final DeferredHolder<MobEffect, MobEffect> SET_BONUS = MOB_EFFECTS.register(SetBonus.EFFECT_ID.getPath(), SetBonusEffect::new);

    public static void register(IEventBus eventBus) {
        MOB_EFFECTS.register(eventBus);
    }
}
