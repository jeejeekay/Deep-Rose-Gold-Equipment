package net.igobyjake.deeprosegold.effect;

import net.igobyjake.deeprosegold.config.DrgConfig;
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
