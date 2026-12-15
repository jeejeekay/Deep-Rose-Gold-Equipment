package net.igobyjake.deeprosegold.config;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.fml.event.config.ModConfigEvent;
import net.neoforged.neoforge.common.ModConfigSpec;

/**
 * NeoForge side of the settings: config/deeprosegold-common.toml, also editable in game from
 * Mods -> Deep Rose Gold Equipment -> Config (NeoForge draws that screen for us). Whenever the file is
 * loaded or changed, the values are copied into DrgConfig.
 */
public final class ModConfigs {
    public static final ModConfigSpec SPEC;
    private static final ModConfigSpec.DoubleValue SONIC_COUNTER_CHANCE;
    private static final ModConfigSpec.DoubleValue SONIC_COUNTER_DAMAGE;
    private static final ModConfigSpec.IntValue SONIC_COUNTER_COOLDOWN;
    private static final ModConfigSpec.BooleanValue ECHOLOCATION;
    private static final ModConfigSpec.BooleanValue ECHOLOCATION_SNEAK_ONLY;
    private static final ModConfigSpec.DoubleValue ECHOLOCATION_RANGE;
    private static final ModConfigSpec.DoubleValue ECHOLOCATION_FULL_GLOW;
    private static final ModConfigSpec.IntValue HEARTBEAT_INTERVAL;
    private static final ModConfigSpec.BooleanValue SET_BONUS_EFFECT;

    static {
        ModConfigSpec.Builder builder = new ModConfigSpec.Builder();
        SONIC_COUNTER_CHANCE = builder.comment("Chance (0-1) that something hitting you gets a sonic boom back.").translation("deeprosegold.configuration.sonic_counter_chance")
                .defineInRange("sonic_counter_chance", 0.25, 0.0, 1.0);
        SONIC_COUNTER_DAMAGE = builder.comment("Damage of the sonic boom (ignores armor and shields, like the warden's). 2 = one heart.").translation("deeprosegold.configuration.sonic_counter_damage")
                .defineInRange("sonic_counter_damage", 6.0, 0.0, 100.0);
        SONIC_COUNTER_COOLDOWN = builder.comment("Ticks between sonic booms (20 = 1 second).").translation("deeprosegold.configuration.sonic_counter_cooldown")
                .defineInRange("sonic_counter_cooldown", 60, 0, 1200);
        ECHOLOCATION = builder.comment("Wearing the full set lets you sense mobs through walls: a heartbeat sends out a ring, and noisy mobs glow.").translation("deeprosegold.configuration.echolocation")
                .define("echolocation", true);
        ECHOLOCATION_SNEAK_ONLY = builder.comment("Only sense mobs while sneaking.").translation("deeprosegold.configuration.echolocation_sneak_only")
                .define("echolocation_sneak_only", false);
        ECHOLOCATION_RANGE = builder.comment("How far (blocks) you sense mobs.").translation("deeprosegold.configuration.echolocation_range")
                .defineInRange("echolocation_range", 32.0, 4.0, 64.0);
        ECHOLOCATION_FULL_GLOW = builder.comment("Mobs this close (blocks) glow brightest; farther ones fade.").translation("deeprosegold.configuration.echolocation_full_glow")
                .defineInRange("echolocation_full_glow", 8.0, 0.0, 64.0);
        HEARTBEAT_INTERVAL = builder.comment("Ticks between heartbeats (20 = 1 second).").translation("deeprosegold.configuration.heartbeat_interval")
                .defineInRange("heartbeat_interval", 100, 20, 1200);
        SET_BONUS_EFFECT = builder.comment("Show the 'Deep Rosey' effect while the full set is worn. The bonus works either way.").translation("deeprosegold.configuration.set_bonus_effect")
                .define("set_bonus_effect", true);
        SPEC = builder.build();
    }

    private ModConfigs() {}

    public static void register(IEventBus modEventBus, ModContainer container) {
        container.registerConfig(ModConfig.Type.COMMON, SPEC);
        // These only fire for this mod's own config file.
        modEventBus.addListener(ModConfigEvent.Loading.class, event -> apply());
        modEventBus.addListener(ModConfigEvent.Reloading.class, event -> apply());
    }

    private static void apply() {
        DrgConfig.sonicCounterChance = SONIC_COUNTER_CHANCE.get();
        DrgConfig.sonicCounterDamage = SONIC_COUNTER_DAMAGE.get();
        DrgConfig.sonicCounterCooldown = SONIC_COUNTER_COOLDOWN.get();
        DrgConfig.echolocation = ECHOLOCATION.get();
        DrgConfig.echolocationSneakOnly = ECHOLOCATION_SNEAK_ONLY.get();
        DrgConfig.echolocationRange = ECHOLOCATION_RANGE.get();
        DrgConfig.echolocationFullGlow = ECHOLOCATION_FULL_GLOW.get();
        DrgConfig.heartbeatInterval = HEARTBEAT_INTERVAL.get();
        DrgConfig.setBonusEffect = SET_BONUS_EFFECT.get();
    }
}
