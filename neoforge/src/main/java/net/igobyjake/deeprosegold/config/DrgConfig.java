package net.igobyjake.deeprosegold.config;

/**
 * Deep Rose Gold Equipment's settings, as plain values the rest of the mod reads every time it uses them,
 * so changes apply straight away (no restart).
 *
 * The loader keeps these up to date: NeoForge from its config file in config/ (and its built-in
 * config screen), Fabric from config/deeprosegold.json (and the Mod Menu + Cloth Config screen).
 *
 * Vanilla-only (same file on Fabric and NeoForge).
 */
public final class DrgConfig {
    /** Chance (0-1) that something hitting you gets a sonic boom back. */
    public static double sonicCounterChance = 0.25;
    /** Damage of the sonic boom (ignores armor and shields, like the warden's). 2 = one heart. */
    public static double sonicCounterDamage = 6.0;
    /** Ticks between sonic booms (20 = 1 second). */
    public static int sonicCounterCooldown = 60;
    /** Wearing the full set lets you sense mobs through walls: a heartbeat sends out a ring, and noisy mobs glow. */
    public static boolean echolocation = true;
    /** Only sense mobs while sneaking. */
    public static boolean echolocationSneakOnly = false;
    /** How far (blocks) you sense mobs. */
    public static double echolocationRange = 32.0;
    /** Mobs this close (blocks) glow brightest; farther ones fade. */
    public static double echolocationFullGlow = 8.0;
    /** Ticks between heartbeats (20 = 1 second). */
    public static int heartbeatInterval = 100;
    /** Show the 'Deep Rosey' effect while the full set is worn. The bonus works either way. */
    public static boolean setBonusEffect = true;

    private DrgConfig() {}
}
