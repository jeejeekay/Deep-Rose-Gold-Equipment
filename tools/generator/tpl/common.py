# Java sources shared by both loaders (vanilla-only). Placeholders: @@MOD@@ @@Mod@@ (class prefix) @@NAME@@ @@PREFIX@@ ...
TAGS = '''package net.igobyjake.@@MOD@@.util;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;

// Vanilla-only (same file on Fabric and NeoForge).
public class ModTags {
    private static final String MOD_ID = "@@MOD@@";

    public static class Items {
        /** What repairs @@NAME_LC@@ gear in an anvil. */
        public static final TagKey<Item> REPAIRABLE = TagKey.create(Registries.ITEM, id("@@PREFIX@@_gold_repairable"));
        /** The four armor pieces; wearing all of them turns on the set bonus. */
        public static final TagKey<Item> ARMOR = TagKey.create(Registries.ITEM, id("@@PREFIX@@_gold_armor"));
    }

    private static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(MOD_ID, path);
    }
}
'''

TOOL_TIERS = '''package net.igobyjake.@@MOD@@.item;

import net.igobyjake.@@MOD@@.util.ModTags;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.item.ToolMaterial;

public class ModToolTiers {
    // Diamond mining level, durability (1561) and damage (+3); rose gold's mining speed (10) and enchantability (45).
    public static final ToolMaterial @@UPPER@@_GOLD = new ToolMaterial(BlockTags.INCORRECT_FOR_DIAMOND_TOOL,
            1561, 10.0F, 3.0F, 45, ModTags.Items.REPAIRABLE);
}
'''

ARMOR_MATERIALS = '''package net.igobyjake.@@MOD@@.item;

import net.igobyjake.@@MOD@@.@@MOD@@;
import net.igobyjake.@@MOD@@.util.ModTags;
@@UTIL_IMPORT@@
import net.minecraft.core.Registry;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAsset;

import java.util.EnumMap;

public class ModArmorMaterials {
    public static final ResourceKey<? extends Registry<EquipmentAsset>> ROOT_ID = ResourceKey.createRegistryKey(Identifier.withDefaultNamespace("equipment_asset"));
    // -> assets/@@MOD@@/equipment/@@PREFIX@@_gold.json (what the worn armor looks like)
    public static final ResourceKey<EquipmentAsset> @@UPPER@@_GOLD = ResourceKey.create(ROOT_ID, Identifier.fromNamespaceAndPath(@@MOD@@.MOD_ID, "@@PREFIX@@_gold"));

    // Diamond's numbers (33 durability multiplier, 3/6/8/3 armor, 2 toughness), rose gold's enchantability (45).
    public static final ArmorMaterial @@UPPER@@_GOLD_ARMOR_MATERIAL = new ArmorMaterial(33,
            Util.make(new EnumMap<>(ArmorType.class), attribute -> {
                attribute.put(ArmorType.BOOTS, 3);
                attribute.put(ArmorType.LEGGINGS, 6);
                attribute.put(ArmorType.CHESTPLATE, 8);
                attribute.put(ArmorType.HELMET, 3);
                attribute.put(ArmorType.BODY, 11);
            }), 45, SoundEvents.ARMOR_EQUIP_DIAMOND,
            2.0F, 0.0F, ModTags.Items.REPAIRABLE, @@UPPER@@_GOLD);
}
'''

EFFECT = '''package net.igobyjake.@@MOD@@.effect;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;

/**
 * "@@EFFECT_NAME@@": only a label. It shows the full-set bonus in the inventory; the actual
 * bonus lives in SetBonus and depends on the armor, not on this effect.
 */
public class SetBonusEffect extends MobEffect {
    public SetBonusEffect() {
        super(MobEffectCategory.BENEFICIAL, @@EFFECT_COLOR@@);
    }
}
'''

SET_BONUS = '''package net.igobyjake.@@MOD@@.effect;

import net.igobyjake.@@MOD@@.config.@@Mod@@Config;
import net.igobyjake.@@MOD@@.util.ModTags;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;

/**
 * Full-set helpers. While a player wears the whole set they have the "@@EFFECT_NAME@@" effect,
 * so the bonus shows in the inventory. Vanilla-only (same file on Fabric and NeoForge).
 */
public final class SetBonus {
    /** How often (in ticks) players are checked for the set-bonus effect. */
    public static final int CHECK_TICKS = 10;
    public static final Identifier EFFECT_ID = Identifier.fromNamespaceAndPath("@@MOD@@", "@@EFFECT@@");

    private static final EquipmentSlot[] SLOTS = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};

    private SetBonus() {}

    public static boolean hasFullSet(LivingEntity entity) {
        for (EquipmentSlot slot : SLOTS) {
            if (!entity.getItemBySlot(slot).is(ModTags.Items.ARMOR)) return false;
        }
        return true;
    }

    /** Gives the effect while the full set is worn, and takes it away when it isn't. */
    public static void update(LivingEntity entity) {
        Holder<MobEffect> effect = BuiltInRegistries.MOB_EFFECT.get(EFFECT_ID).orElse(null);
        if (effect == null) return;
        boolean wearing = @@Mod@@Config.setBonusEffect && hasFullSet(entity);
        MobEffectInstance current = entity.getEffect(effect);
        if (wearing && current == null) {
            // Infinite, no particles, icon shown in the inventory and HUD.
            entity.addEffect(new MobEffectInstance(effect, MobEffectInstance.INFINITE_DURATION, 0, true, false, true));
        } else if (!wearing && current != null) {
            entity.removeEffect(effect);
        }
    }
}
'''

SONIC = '''package net.igobyjake.@@MOD@@.effect;

import net.igobyjake.@@MOD@@.config.DrgConfig;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

import java.util.Map;
import java.util.UUID;
import java.util.WeakHashMap;

/**
 * Sonic counter: when something hurts a wearer of the full set (in melee or from range), there's a
 * chance the wearer answers with a small warden sonic boom: the warden's beam, sound and damage type
 * (ignores armor and shields), plus a push. Vanilla-only (same file on Fabric and NeoForge).
 */
public final class SonicCounter {
    /** Like the warden: too far away and the boom doesn't reach. */
    public static final double MAX_RANGE = 15.0;
    private static final Map<UUID, Long> LAST_BOOM = new WeakHashMap<>();

    private SonicCounter() {}

    /** Called after the victim actually took a hit. */
    public static void afterHurt(LivingEntity victim, DamageSource source) {
        if (!(victim.level() instanceof ServerLevel level)) return;
        Entity attacker = source.getEntity();
        if (!(attacker instanceof LivingEntity target) || attacker == victim || !target.isAlive()) return;
        if (source.is(DamageTypes.SONIC_BOOM)) return;   // no ping-pong between two sets
        if (!SetBonus.hasFullSet(victim) || victim.distanceTo(target) > MAX_RANGE) return;
        long now = level.getGameTime();
        Long last = LAST_BOOM.get(victim.getUUID());
        if (last != null && now - last < DrgConfig.sonicCounterCooldown) return;
        if (victim.getRandom().nextFloat() >= DrgConfig.sonicCounterChance) return;
        LAST_BOOM.put(victim.getUUID(), now);
        boom(level, victim, target);
    }

    public static void boom(ServerLevel level, LivingEntity from, LivingEntity target) {
        // The warden's beam: a sonic boom particle every block along the line.
        Vec3 start = from.position().add(0.0, from.getBbHeight() * 0.6, 0.0);
        Vec3 line = target.getEyePosition().subtract(start);
        Vec3 dir = line.normalize();
        for (int i = 1; i < Math.floor(line.length()) + 3; i++) {
            Vec3 p = start.add(dir.scale(i));
            level.sendParticles(ParticleTypes.SONIC_BOOM, p.x, p.y, p.z, 1, 0.0, 0.0, 0.0, 0.0);
        }
        level.playSound(null, from.getX(), from.getY(), from.getZ(), SoundEvents.WARDEN_SONIC_BOOM, SoundSource.PLAYERS, 1.0F, 1.2F);
        target.hurtServer(level, level.damageSources().sonicBoom(from), (float) DrgConfig.sonicCounterDamage);
        target.knockback(0.8, from.getX() - target.getX(), from.getZ() - target.getZ());
    }
}
'''

ECHO = '''package net.igobyjake.@@MOD@@.client;

import net.igobyjake.@@MOD@@.config.DrgConfig;
import net.igobyjake.@@MOD@@.effect.SetBonus;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/**
 * Echolocation (client only - only the wearer sees it). While wearing the full set:
 *  - every few seconds you hear the warden's heartbeat, and a ring of sculk sparks spreads out from you;
 *    each mob outlines (through walls) for a moment when the ring reaches it;
 *  - mobs making noise (moving, getting hurt, swinging) keep glowing while they do.
 * Outlines are white when close (within echolocation_full_glow) and fade to dim grey at the edge of
 * echolocation_range. Mobs that stand still or sneak make no noise, like for the warden.
 * The outline itself is drawn by mixin/EntityGlowMixin, which asks glowColor() for each entity.
 */
public final class Echolocation {
    /** How fast the ring spreads (blocks per second). */
    public static final double RING_SPEED = 16.0;
    /** Seconds a pulse / a noise takes to fade out. */
    private static final float PULSE_FADE_TICKS = 30.0F;
    private static final float NOISE_HOLD_TICKS = 20.0F;
    /** Outlines never go darker than this (0-1), so far mobs are still visible. */
    private static final float MIN_BRIGHTNESS = 0.3F;

    private static final class Glow {
        float pulse;      // 1 when the ring passes, fades out
        float noise;      // 1 while making noise, fades out
        float proximity;  // 1 close by -> MIN_BRIGHTNESS at the edge of the range
    }

    private static final Map<Integer, Glow> GLOWS = new HashMap<>();
    private static final Set<Integer> PULSED = new HashSet<>();
    private static int beatTimer;
    private static double ringRadius = -1;
    private static Vec3 ringCenter = Vec3.ZERO;

    private Echolocation() {}

    public static void tick(Minecraft mc) {
        LocalPlayer player = mc.player;
        boolean active = player != null && mc.level != null && DrgConfig.echolocation && SetBonus.hasFullSet(player)
                && (!DrgConfig.echolocationSneakOnly || player.isShiftKeyDown());
        if (!active) {
            GLOWS.clear();
            ringRadius = -1;
            beatTimer = 0;
            return;
        }
        if (mc.isPaused()) return;

        // Heartbeat: sound + a new ring.
        if (--beatTimer <= 0) {
            beatTimer = DrgConfig.heartbeatInterval;
            ringRadius = 0;
            ringCenter = player.position();
            PULSED.clear();
            mc.level.playLocalSound(player.getX(), player.getY(), player.getZ(), SoundEvents.WARDEN_HEARTBEAT,
                    SoundSource.PLAYERS, 0.6F, 1.0F, false);
        }

        for (Glow g : GLOWS.values()) {
            g.pulse = Math.max(0.0F, g.pulse - 1.0F / PULSE_FADE_TICKS);
            g.noise = Math.max(0.0F, g.noise - 1.0F / NOISE_HOLD_TICKS);
        }

        double range = DrgConfig.echolocationRange;
        for (LivingEntity e : mc.level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(range))) {
            if (e == player || e instanceof ArmorStand || !e.isAlive()) continue;
            double d = e.distanceTo(player);
            if (d > range) continue;
            Glow g = GLOWS.computeIfAbsent(e.getId(), id -> new Glow());
            g.proximity = proximity(d, range);
            double moved = Math.abs(e.getX() - e.xo) + Math.abs(e.getY() - e.yo) + Math.abs(e.getZ() - e.zo);
            boolean noisy = (moved > 0.01 && !e.isCrouching()) || e.hurtTime > 0 || e.swinging;
            if (noisy) g.noise = 1.0F;
            if (ringRadius >= 0 && e.position().distanceTo(ringCenter) <= ringRadius && PULSED.add(e.getId())) g.pulse = 1.0F;
        }
        GLOWS.entrySet().removeIf(entry -> {
            Entity e = mc.level.getEntity(entry.getKey());
            Glow g = entry.getValue();
            return e == null || e.distanceTo(player) > range || (g.pulse <= 0 && g.noise <= 0);
        });

        // The ring: sculk sparks on a growing circle at foot height.
        if (ringRadius >= 0) {
            if (player.tickCount % 2 == 0 && ringRadius > 0.5) {
                int points = (int) Math.min(72, Math.ceil(2 * Math.PI * ringRadius / 1.5));
                for (int i = 0; i < points; i++) {
                    double a = 2 * Math.PI * i / points;
                    mc.level.addParticle(ParticleTypes.SCULK_CHARGE_POP, ringCenter.x + Math.cos(a) * ringRadius,
                            ringCenter.y + 0.15, ringCenter.z + Math.sin(a) * ringRadius, 0.0, 0.02, 0.0);
                }
            }
            ringRadius += RING_SPEED / 20.0;
            if (ringRadius > range) ringRadius = -1;
        }
    }

    private static float proximity(double distance, double range) {
        double full = Math.min(DrgConfig.echolocationFullGlow, range);
        if (distance <= full) return 1.0F;
        double t = (distance - full) / Math.max(0.001, range - full);
        return (float) (1.0 - t * (1.0 - MIN_BRIGHTNESS));
    }

    /** -1 = no echolocation outline; otherwise an RGB grey/white for the outline. */
    public static int glowColor(Entity entity) {
        Glow g = GLOWS.get(entity.getId());
        if (g == null) return -1;
        float b = Math.max(g.pulse, g.noise) * g.proximity;
        if (b < 0.05F) return -1;
        int v = Math.min(255, Math.round(255 * b));
        return v << 16 | v << 8 | v;
    }
}
'''

GLOW_MIXIN = '''package net.igobyjake.@@MOD@@.mixin;

import net.igobyjake.@@MOD@@.client.Echolocation;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Client only (listed under "client" in the mixins file): draws the echolocation outlines.
 * Glowing uses vanilla's outline; its colour normally comes from the entity's team colour.
 * Only on the client's copy of entities, so other players and the server never see it.
 */
@Mixin(Entity.class)
public abstract class EntityGlowMixin {
    @Inject(method = "isCurrentlyGlowing", at = @At("RETURN"), cancellable = true)
    private void @@MOD@@$echoGlow(CallbackInfoReturnable<Boolean> cir) {
        Entity self = (Entity) (Object) this;
        if (!cir.getReturnValueZ() && self.level().isClientSide() && Echolocation.glowColor(self) >= 0) cir.setReturnValue(true);
    }

    @Inject(method = "getTeamColor", at = @At("HEAD"), cancellable = true)
    private void @@MOD@@$echoColor(CallbackInfoReturnable<Integer> cir) {
        Entity self = (Entity) (Object) this;
        if (!self.level().isClientSide()) return;
        int color = Echolocation.glowColor(self);
        if (color >= 0) cir.setReturnValue(color);
    }
}
'''

DEFLECT = '''package net.igobyjake.@@MOD@@.effect;

import net.igobyjake.@@MOD@@.config.CrgConfig;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;

/**
 * Deflect: a hit from a mob or player (melee or projectile) sometimes does no damage at all, with the
 * sound a creaking makes when you hit it while its heart protects it. The chance goes up while
 * sneaking. Vanilla-only (same file on Fabric and NeoForge).
 */
public final class Deflect {
    private Deflect() {}

    /** @return true if this hit should be cancelled. Called before any damage is applied. */
    public static boolean tryDeflect(LivingEntity victim, DamageSource source) {
        if (!(victim.level() instanceof ServerLevel level)) return false;
        if (source.getEntity() == null || source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        if (!SetBonus.hasFullSet(victim)) return false;
        double chance = CrgConfig.deflectChance * (victim.isCrouching() ? CrgConfig.sneakDeflectMultiplier : 1.0);
        if (victim.getRandom().nextFloat() >= chance) return false;
        level.playSound(null, victim.getX(), victim.getY(), victim.getZ(), SoundEvents.CREAKING_SWAY, SoundSource.PLAYERS, 1.0F, 1.0F);
        return true;
    }
}
'''
