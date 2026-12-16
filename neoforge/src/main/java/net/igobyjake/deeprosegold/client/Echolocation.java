package net.igobyjake.deeprosegold.client;

import net.igobyjake.deeprosegold.config.DrgConfig;
import net.igobyjake.deeprosegold.effect.ModEffects;
import net.igobyjake.deeprosegold.effect.SetBonus;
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
