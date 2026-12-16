package net.igobyjake.deeprosegold.effect;

import net.igobyjake.deeprosegold.config.DrgConfig;
import net.igobyjake.deeprosegold.util.ModTags;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;

/**
 * Full-set helpers. While a player wears the whole set they have the "Deepsight" effect,
 * so the bonus shows in the inventory. Vanilla-only (same file on Fabric and NeoForge).
 */
public final class SetBonus {
    /** How often (in ticks) players are checked for the set-bonus effect. */
    public static final int CHECK_TICKS = 10;
    public static final Identifier EFFECT_ID = Identifier.fromNamespaceAndPath("deeprosegold", "deep_rosey");

    private static final EquipmentSlot[] SLOTS = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};

    private SetBonus() {}

    public static boolean hasFullSet(LivingEntity entity) {
        for (EquipmentSlot slot : SLOTS) {
            if (!entity.getItemBySlot(slot).is(ModTags.Items.ARMOR)) return false;
        }
        return true;
    }

    /** A horse or nautilus wearing this mod's mount armor (that one piece is its whole set). */
    public static boolean wearsMountArmor(LivingEntity entity) {
        return entity.getItemBySlot(EquipmentSlot.BODY).is(ModTags.Items.MOUNT_ARMOR);
    }

    /** The bonus is on: the full set, an armored mount, or someone riding an armored mount. */
    public static boolean hasBonus(LivingEntity entity) {
        return hasFullSet(entity) || wearsMountArmor(entity)
                || (entity.getVehicle() instanceof LivingEntity mount && wearsMountArmor(mount));
    }

    /** Gives the effect while the full set is worn, and takes it away when it isn't. */
    public static void update(LivingEntity entity) {
        Holder<MobEffect> effect = BuiltInRegistries.MOB_EFFECT.get(EFFECT_ID).orElse(null);
        if (effect == null) return;
        boolean wearing = DrgConfig.setBonusEffect && hasBonus(entity);
        MobEffectInstance current = entity.getEffect(effect);
        if (wearing && current == null) {
            // Infinite, no particles, icon shown in the inventory and HUD.
            entity.addEffect(new MobEffectInstance(effect, MobEffectInstance.INFINITE_DURATION, 0, true, false, true));
        } else if (!wearing && current != null) {
            entity.removeEffect(effect);
        }
    }
}
