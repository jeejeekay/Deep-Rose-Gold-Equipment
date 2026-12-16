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
        /** Horse and nautilus armor: one piece gives the mount, and whoever rides it, the set bonus. */
        public static final TagKey<Item> MOUNT_ARMOR = TagKey.create(Registries.ITEM, id("@@PREFIX@@_gold_mount_armor"));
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
        boolean wearing = @@Mod@@Config.setBonusEffect && hasBonus(entity);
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
 * (ignores armor and shields). Vanilla-only (same file on Fabric and NeoForge).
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
        if (!SetBonus.hasBonus(victim) || victim.distanceTo(target) > MAX_RANGE) return;   // full set, armored mount or its rider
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
    }
}
'''

ECHO = '''package net.igobyjake.@@MOD@@.client;

import net.igobyjake.@@MOD@@.config.DrgConfig;
import net.igobyjake.@@MOD@@.effect.ModEffects;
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

import java.util.Collections;
import java.util.Map;
import java.util.Set;
import java.util.WeakHashMap;

/**
 * Echolocation (client only - only you see it). While wearing the full set, or with the Deep Vision effect:
 *  - while sneaking, every few seconds you hear the warden's heartbeat and a ring of sculk sparks spreads
 *    out from you; each mob outlines (through walls) for a moment when the ring reaches it;
 *  - mobs making noise (moving, or using an item like a bow) keep glowing while they do.
 * Outlines are white when close (within echolocation_full_glow) and fade to grey at the edge of
 * echolocation_range; far ones also fade out faster. Mobs that stand still or sneak make no noise.
 * The outline itself is drawn by mixin/EntityGlowMixin, which asks glowColor() for each entity.
 * Entities are tracked by object (weakly), never by network id: some client entities (e.g. ones only
 * made for rendering) have no id yet, and asking for it throws.
 */
public final class Echolocation {
    /** How fast the ring spreads (blocks per second). */
    public static final double RING_SPEED = 16.0;
    /** A ring of particles every this many ticks while it spreads, at most RING_POINTS around. */
    private static final int RING_EVERY_TICKS = 4;
    private static final int RING_POINTS = 32;
    /** Ticks a pulse / a noise takes to fade out for a close mob; far mobs fade faster. */
    private static final float PULSE_FADE_TICKS = 30.0F;
    private static final float NOISE_HOLD_TICKS = 20.0F;
    /** Outlines never go darker than this (0-1) while shown, and disappear below CUTOFF. */
    private static final float MIN_BRIGHTNESS = 0.35F;
    private static final float CUTOFF = 0.2F;

    private static final class Glow {
        float pulse;      // 1 when the ring passes, fades out
        float noise;      // 1 while making noise, fades out
        float proximity;  // 1 close by -> MIN_BRIGHTNESS at the edge of the range
    }

    private static final Map<Entity, Glow> GLOWS = new WeakHashMap<>();
    private static final Set<Entity> PULSED = Collections.newSetFromMap(new WeakHashMap<>());
    private static int beatTimer;
    private static double ringRadius = -1;
    private static int ringTicks;
    private static Vec3 ringCenter = Vec3.ZERO;

    private Echolocation() {}

    /** Full set or the Deep Vision effect. */
    public static boolean canSense(LocalPlayer player) {
        return SetBonus.hasFullSet(player) || player.hasEffect(ModEffects.DEEP_VISION);
    }

    /** Players this close to a ridden mount in the mount armor share its echolocation (Jake, 2026-12-15). */
    public static final double MOUNT_SHARE_RANGE = 16.0;
    private static boolean mountNearby;
    private static int mountCheck;

    /**
     * Is a horse or nautilus in the mount armor being ridden near this player (their own mount counts)? Mounts can't
     * sneak, so while this is true the heartbeat runs all the time. Everyone's game can see what a mount wears, so
     * each nearby player works this out for themselves; nothing is sent between players.
     */
    private static boolean riddenMountNearby(Minecraft mc, LocalPlayer player) {
        for (LivingEntity e : mc.level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(MOUNT_SHARE_RANGE))) {
            if (e.isVehicle() && SetBonus.wearsMountArmor(e) && e.distanceTo(player) <= MOUNT_SHARE_RANGE) return true;
        }
        return false;
    }

    public static void tick(Minecraft mc) {
        LocalPlayer player = mc.player;
        if (beatTimer > 0 && !(mc.isPaused())) beatTimer--;
        if (player == null || mc.level == null) mountNearby = false;
        else if (--mountCheck <= 0) { mountCheck = 10; mountNearby = riddenMountNearby(mc, player); }
        boolean mounted = mountNearby;
        boolean active = player != null && mc.level != null && DrgConfig.echolocation && (canSense(player) || mounted)
                && (!DrgConfig.echolocationSneakOnly || player.isShiftKeyDown() || mounted);
        if (!active) {
            GLOWS.clear();
            PULSED.clear();
            ringRadius = -1;
            return;
        }
        if (mc.isPaused()) return;

        // Heartbeat (only while sneaking): sound + a new ring.
        if ((player.isShiftKeyDown() || mounted) && beatTimer <= 0) {
            beatTimer = DrgConfig.heartbeatInterval;
            ringRadius = 0;
            ringTicks = 0;
            ringCenter = player.position();
            PULSED.clear();
            mc.level.playLocalSound(player.getX(), player.getY(), player.getZ(), SoundEvents.WARDEN_HEARTBEAT,
                    SoundSource.PLAYERS, 0.6F, 1.0F, false);
        }

        double range = DrgConfig.echolocationRange;
        for (LivingEntity e : mc.level.getEntitiesOfClass(LivingEntity.class, player.getBoundingBox().inflate(range))) {
            if (e == player || e instanceof ArmorStand || !e.isAlive()) continue;
            double d = e.distanceTo(player);
            if (d > range) continue;
            Glow g = GLOWS.computeIfAbsent(e, k -> new Glow());
            g.proximity = proximity(d, range);
            double moved = Math.abs(e.getX() - e.xo) + Math.abs(e.getY() - e.yo) + Math.abs(e.getZ() - e.zo);
            boolean noisy = (moved > 0.01 && !e.isCrouching()) || e.isUsingItem();
            if (noisy) g.noise = 1.0F;
            if (ringRadius >= 0 && e.position().distanceTo(ringCenter) <= ringRadius && PULSED.add(e)) g.pulse = 1.0F;
        }
        // Fade: close mobs take the full time, ones at the edge of the range about a third of it.
        for (Glow g : GLOWS.values()) {
            g.pulse = Math.max(0.0F, g.pulse - 1.0F / (PULSE_FADE_TICKS * g.proximity));
            g.noise = Math.max(0.0F, g.noise - 1.0F / (NOISE_HOLD_TICKS * g.proximity));
        }
        GLOWS.entrySet().removeIf(entry -> {
            Entity e = entry.getKey();
            Glow g = entry.getValue();
            return e.isRemoved() || e.level() != mc.level || e.distanceTo(player) > range || (g.pulse <= 0 && g.noise <= 0);
        });

        // The ring: sculk sparks on a growing circle at foot height, a few blocks apart.
        if (ringRadius >= 0) {
            if (ringTicks++ % RING_EVERY_TICKS == 0 && ringRadius > 0.5) {
                int points = (int) Math.min(RING_POINTS, Math.ceil(2 * Math.PI * ringRadius / 2.5));
                double offset = ringTicks * 0.37;   // don't line the rings up
                for (int i = 0; i < points; i++) {
                    double a = 2 * Math.PI * i / points + offset;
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
        if (GLOWS.isEmpty()) return -1;
        Glow g = GLOWS.get(entity);
        if (g == null) return -1;
        float b = Math.max(g.pulse, g.noise) * g.proximity;
        if (b < CUTOFF) return -1;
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
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.Blocks;

/**
 * Deflect: a hit from a mob or player (melee or projectile) sometimes does no damage at all, with the
 * sound a creaking makes when you hit it while its heart protects it. The chance goes up while
 * sneaking. Bits of resin fly off. Vanilla-only (same file on Fabric and NeoForge).
 */
public final class Deflect {
    private Deflect() {}

    /** @return true if this hit should be cancelled. Called before any damage is applied. */
    public static boolean tryDeflect(LivingEntity victim, DamageSource source) {
        if (!(victim.level() instanceof ServerLevel level)) return false;
        if (source.getEntity() == null || source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) return false;
        if (!SetBonus.hasBonus(victim) && !victim.hasEffect(ModEffects.CREAKING)) return false;   // full set, armored mount or its rider, or the Potion of Creaking
        double chance = CrgConfig.deflectChance * (victim.isCrouching() ? CrgConfig.sneakDeflectMultiplier : 1.0);
        if (victim.getRandom().nextFloat() >= chance) return false;
        level.playSound(null, victim.getX(), victim.getY(), victim.getZ(), SoundEvents.CREAKING_SWAY, SoundSource.PLAYERS, 1.0F, 1.0F);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.RESIN_BLOCK.defaultBlockState()),
                victim.getX(), victim.getY() + victim.getBbHeight() * 0.6, victim.getZ(), 12, 0.3, 0.3, 0.3, 0.1);
        return true;
    }
}
'''

SNEAK_CREAK = '''package net.igobyjake.@@MOD@@.client;

import net.igobyjake.@@MOD@@.effect.SetBonus;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;

/**
 * Client only: a quiet creak when you start sneaking in the full set, so you know the deflect chance
 * just went up. Only you hear it.
 */
public final class SneakCreak {
    private static boolean wasSneaking;

    private SneakCreak() {}

    public static void tick(Minecraft mc) {
        LocalPlayer player = mc.player;
        boolean sneaking = player != null && mc.level != null && player.isShiftKeyDown() && SetBonus.hasFullSet(player);
        if (sneaking && !wasSneaking && !mc.isPaused()) {
            mc.level.playLocalSound(player.getX(), player.getY(), player.getZ(), SoundEvents.CREAKING_FREEZE,
                    SoundSource.PLAYERS, 0.25F, 1.1F, false);
        }
        wasSneaking = sneaking;
    }
}
'''

POTION_EFFECT = '''package net.igobyjake.@@MOD@@.effect;

import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectCategory;

/** @@PNAME@@ (from the potion): @@PDOC@@ */
public class @@PCLS@@ extends MobEffect {
    public @@PCLS@@() {
        super(MobEffectCategory.BENEFICIAL, @@PCOLOR@@);
    }
}
'''

ARMOR_SHINE = '''package net.igobyjake.@@MOD@@.client;

import net.minecraft.resources.Identifier;

/**
 * Client only: the worn armor's shine wave (the same as Wither Rose Gold's). The armor has a second layer
 * (equipment/@@PREFIX@@_gold.json, texture @@PREFIX@@_gold_glint) holding only the glint pixels; it is swapped through
 * @@PREFIX@@_gold_glint_0..23.png so a band sweeps across the armor over 2.4 s, once every 8 s (frame 24 is empty).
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
        if (!path.endsWith("@@PREFIX@@_gold_glint.png")) return tex;
        long t = System.currentTimeMillis() % GLINT_CYCLE_MS;
        int frame = t < GLINT_FRAMES * GLINT_FRAME_MS ? (int) (t / GLINT_FRAME_MS) : GLINT_FRAMES;
        return Identifier.fromNamespaceAndPath(tex.getNamespace(), path.replace("_glint.png", "_glint_" + frame + ".png"));
    }
}
'''

SHINE_MIXIN = '''package net.igobyjake.@@MOD@@.mixin;

import net.igobyjake.@@MOD@@.client.ArmorShine;
import net.minecraft.client.renderer.entity.layers.EquipmentLayerRenderer;
import net.minecraft.resources.Identifier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/**
 * Client only (Fabric): picks the armor shine's current frame (see client/ArmorShine). NeoForge does this through
 * IClientItemExtensions. require = 0: if a Minecraft update moves this call the shine stops instead of crashing.
 */
@Mixin(EquipmentLayerRenderer.class)
public class EquipmentLayerRendererMixin {
    @ModifyArg(method = "renderLayers", require = 0, at = @At(value = "INVOKE",
            target = "Lnet/minecraft/client/renderer/rendertype/RenderTypes;armorCutoutNoCull(Lnet/minecraft/resources/Identifier;)Lnet/minecraft/client/renderer/rendertype/RenderType;"))
    private Identifier @@MOD@@$shineFrame(Identifier texture) {
        return ArmorShine.texture(texture);
    }
@@GLINT@@}
'''
SHINE_MIXIN_GLINT = '''
    @ModifyArg(method = "renderLayers", require = 0, at = @At(value = "INVOKE",
            target = "Lnet/minecraft/client/renderer/rendertype/RenderTypes;armorCutoutNoCullGlint(Lnet/minecraft/resources/Identifier;)Lnet/minecraft/client/renderer/rendertype/RenderType;"))
    private Identifier @@MOD@@$shineFrameGlint(Identifier texture) {
        return ArmorShine.texture(texture);
    }
'''

PULLOUT = '''package net.igobyjake.@@MOD@@.client;

import com.mojang.serialization.MapCodec;
import net.igobyjake.@@MOD@@.@@MOD@@;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.item.properties.numeric.RangeSelectItemModelProperty;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.ItemOwner;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/**
 * Client only: the tools' pull-out shine. After you switch to a tool (or a different item lands in your selected
 * slot) and it has finished coming up into view, this returns the frame number 0..7 for about half a second,
 * otherwise -1. "Up" = vanilla's raise has had time to run and the attack meter is full again (the hand stays
 * lowered while it recharges, so a slow axe shines later than a hoe). The tools' item model
 * definitions (items/*.json) "range_dispatch" on this property (@@MOD@@:pullout) to show <tool>_pullout_<frame>,
 * made by pullout.py; -1 falls back to the normal model. Only your own selected tool plays it (hand and hotbar).
 */
public record PulloutShine() implements RangeSelectItemModelProperty {
    public static final Identifier ID = Identifier.fromNamespaceAndPath(@@MOD@@.MOD_ID, "pullout");
    public static final MapCodec<PulloutShine> MAP_CODEC = MapCodec.unit(new PulloutShine());
    private static final int FRAMES = 8;
    private static final long FRAME_MS = 60;

    private static int lastSlot = -1;
    private static Item lastItem;
    private static final int MIN_RAISE_TICKS = 6;   // vanilla lowers the old item and raises the new one over about 5 ticks
    private static final int MAX_WAIT_TICKS = 40;   // never wait longer than 2 s (e.g. very slow modded attack speeds)
    private static int waiting = -1;                // ticks since the switch while the tool is still coming up; -1 = not waiting
    private static long shineAt = Long.MIN_VALUE / 2;

    /** Every client tick: notices when the selected slot or the item in it changes, then starts the shine once the tool is up. */
    public static void tick(Minecraft mc) {
        LocalPlayer player = mc.player;
        if (player == null) { lastSlot = -1; lastItem = null; waiting = -1; return; }
        int slot = player.getInventory().getSelectedSlot();
        Item item = player.getInventory().getSelectedItem().getItem();
        if (slot != lastSlot || item != lastItem) {
            lastSlot = slot;
            lastItem = item;
            waiting = 0;
        }
        if (waiting >= 0 && ++waiting >= MIN_RAISE_TICKS
                && (player.getAttackStrengthScale(0.0F) >= 0.95F || waiting >= MAX_WAIT_TICKS)) {
            waiting = -1;
            shineAt = System.currentTimeMillis();
        }
    }

    @Override
    public float get(ItemStack stack, ClientLevel level, ItemOwner owner, int seed) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || stack != player.getInventory().getSelectedItem()) return -1;
        long t = System.currentTimeMillis() - shineAt;
        return t >= 0 && t < FRAMES * FRAME_MS ? (float) (t / FRAME_MS) : -1;
    }

    @Override
    public MapCodec<PulloutShine> type() {
        return MAP_CODEC;
    }
}
'''
