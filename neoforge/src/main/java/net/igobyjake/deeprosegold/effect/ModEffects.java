package net.igobyjake.deeprosegold.effect;

import net.igobyjake.deeprosegold.deeprosegold;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.item.alchemy.Potion;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

public class ModEffects {
    public static final DeferredRegister<MobEffect> MOB_EFFECTS = DeferredRegister.create(Registries.MOB_EFFECT, deeprosegold.MOD_ID);

    // Shown while wearing the full set (icon: textures/mob_effect/<id>.png).
    public static final DeferredHolder<MobEffect, MobEffect> SET_BONUS = MOB_EFFECTS.register(SetBonus.EFFECT_ID.getPath(), SetBonusEffect::new);

    // Deep Vision: echolocation without the armor (client/Echolocation checks for it).
    public static final DeferredHolder<MobEffect, MobEffect> DEEP_VISION = MOB_EFFECTS.register("deep_vision", DeepVisionEffect::new);

    // Potion of Deep Vision: awkward potion + echo shard; redstone makes it last longer (times like night vision).
    public static final DeferredRegister<Potion> POTIONS = DeferredRegister.create(Registries.POTION, deeprosegold.MOD_ID);
    public static final DeferredHolder<Potion, Potion> DEEP_VISION_POTION = POTIONS.register("deep_vision",
            () -> new Potion("deep_vision", new MobEffectInstance(DEEP_VISION, 3600)));
    public static final DeferredHolder<Potion, Potion> LONG_DEEP_VISION_POTION = POTIONS.register("long_deep_vision",
            () -> new Potion("deep_vision", new MobEffectInstance(DEEP_VISION, 9600)));

    public static void register(IEventBus eventBus) {
        MOB_EFFECTS.register(eventBus);
        POTIONS.register(eventBus);
    }
}
