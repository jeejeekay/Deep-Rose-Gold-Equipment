package net.igobyjake.deeprosegold.client;

import net.igobyjake.deeprosegold.config.DrgConfig;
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
