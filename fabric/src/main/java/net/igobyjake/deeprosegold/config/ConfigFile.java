package net.igobyjake.deeprosegold.config;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.loader.api.FabricLoader;
import net.igobyjake.deeprosegold.deeprosegold;

import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Fabric side of the settings: config/deeprosegold.json. Loaded at startup; edited in game through
 * Mod Menu + Cloth Config if they're installed (see ClothConfigScreen). Changes apply straight away.
 */
public final class ConfigFile {
    private static final Path PATH = FabricLoader.getInstance().getConfigDir().resolve("deeprosegold.json");
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();

    private ConfigFile() {}

    public static void load() {
        try {
            if (Files.exists(PATH)) {
                JsonObject json = JsonParser.parseString(Files.readString(PATH)).getAsJsonObject();
                DrgConfig.sonicCounterChance = clamp(json, "sonic_counter_chance", DrgConfig.sonicCounterChance, 0.0, 1.0);
                DrgConfig.sonicCounterDamage = clamp(json, "sonic_counter_damage", DrgConfig.sonicCounterDamage, 0.0, 100.0);
                DrgConfig.sonicCounterCooldown = (int) clamp(json, "sonic_counter_cooldown", DrgConfig.sonicCounterCooldown, 0, 1200);
                DrgConfig.echolocation = bool(json, "echolocation", DrgConfig.echolocation);
                DrgConfig.echolocationSneakOnly = bool(json, "echolocation_sneak_only", DrgConfig.echolocationSneakOnly);
                DrgConfig.echolocationRange = clamp(json, "echolocation_range", DrgConfig.echolocationRange, 4.0, 64.0);
                DrgConfig.echolocationFullGlow = clamp(json, "echolocation_full_glow", DrgConfig.echolocationFullGlow, 0.0, 64.0);
                DrgConfig.heartbeatInterval = (int) clamp(json, "heartbeat_interval", DrgConfig.heartbeatInterval, 20, 1200);
                DrgConfig.setBonusEffect = bool(json, "set_bonus_effect", DrgConfig.setBonusEffect);
            }
        } catch (Exception e) {
            deeprosegold.LOGGER.warn("Couldn't read " + PATH + ", using defaults", e);
        }
        save();   // writes the file the first time, and adds any settings that are missing
    }

    public static void save() {
        JsonObject json = new JsonObject();
        json.addProperty("_comment", "Deep Rose Gold Equipment settings. Chances are 0-1, cooldowns/intervals are in ticks (20 = 1 second), ranges in blocks.");
        json.addProperty("sonic_counter_chance", DrgConfig.sonicCounterChance);
        json.addProperty("sonic_counter_damage", DrgConfig.sonicCounterDamage);
        json.addProperty("sonic_counter_cooldown", DrgConfig.sonicCounterCooldown);
        json.addProperty("echolocation", DrgConfig.echolocation);
        json.addProperty("echolocation_sneak_only", DrgConfig.echolocationSneakOnly);
        json.addProperty("echolocation_range", DrgConfig.echolocationRange);
        json.addProperty("echolocation_full_glow", DrgConfig.echolocationFullGlow);
        json.addProperty("heartbeat_interval", DrgConfig.heartbeatInterval);
        json.addProperty("set_bonus_effect", DrgConfig.setBonusEffect);
        try {
            Files.createDirectories(PATH.getParent());
            Files.writeString(PATH, GSON.toJson(json));
        } catch (Exception e) {
            deeprosegold.LOGGER.warn("Couldn't write " + PATH, e);
        }
    }

    private static double clamp(JsonObject json, String key, double fallback, double min, double max) {
        return json.has(key) ? Math.max(min, Math.min(max, json.get(key).getAsDouble())) : fallback;
    }

    private static boolean bool(JsonObject json, String key, boolean fallback) {
        return json.has(key) ? json.get(key).getAsBoolean() : fallback;
    }
}
