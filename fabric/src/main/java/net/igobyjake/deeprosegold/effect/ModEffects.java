package net.igobyjake.deeprosegold.effect;

import net.igobyjake.deeprosegold.deeprosegold;
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.resources.Identifier;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.item.alchemy.Potion;

public class ModEffects {
    // Shown while wearing the full set (icon: textures/mob_effect/<id>.png).
    public static final Holder<MobEffect> SET_BONUS =
            Registry.registerForHolder(BuiltInRegistries.MOB_EFFECT, SetBonus.EFFECT_ID, new SetBonusEffect());

    // Deep Vision: echolocation without the armor (client/Echolocation checks for it).
    public static final Holder<MobEffect> DEEP_VISION =
            Registry.registerForHolder(BuiltInRegistries.MOB_EFFECT, Identifier.fromNamespaceAndPath(deeprosegold.MOD_ID, "deep_vision"), new DeepVisionEffect());

    // Potion of Deep Vision: awkward potion + echo shard; redstone makes it last longer (times like night vision).
    public static final Holder<Potion> DEEP_VISION_POTION = Registry.registerForHolder(BuiltInRegistries.POTION,
            Identifier.fromNamespaceAndPath(deeprosegold.MOD_ID, "deep_vision"), new Potion("deep_vision", new MobEffectInstance(DEEP_VISION, 3600)));
    public static final Holder<Potion> LONG_DEEP_VISION_POTION = Registry.registerForHolder(BuiltInRegistries.POTION,
            Identifier.fromNamespaceAndPath(deeprosegold.MOD_ID, "long_deep_vision"), new Potion("deep_vision", new MobEffectInstance(DEEP_VISION, 9600)));

    public static void registerModEffects() {
        deeprosegold.LOGGER.info("Registering effects for " + deeprosegold.MOD_ID);
    }
}
