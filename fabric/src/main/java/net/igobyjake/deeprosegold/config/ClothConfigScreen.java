package net.igobyjake.deeprosegold.config;

import me.shedaniel.clothconfig2.api.ConfigBuilder;
import me.shedaniel.clothconfig2.api.ConfigCategory;
import me.shedaniel.clothconfig2.api.ConfigEntryBuilder;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/** The in-game settings screen on Fabric, drawn by Cloth Config. Only loaded when Cloth Config is installed. */
public final class ClothConfigScreen {
    private ClothConfigScreen() {}

    private static Component name(String key) {
        return Component.translatable("deeprosegold.configuration." + key);
    }

    private static Component tip(String key) {
        return Component.translatable("deeprosegold.configuration." + key + ".tooltip");
    }

    public static Screen create(Screen parent) {
        ConfigBuilder builder = ConfigBuilder.create()
                .setParentScreen(parent)
                .setTitle(Component.translatable("deeprosegold.configuration.title"))
                .setSavingRunnable(ConfigFile::save);
        ConfigEntryBuilder e = builder.entryBuilder();
        ConfigCategory general = builder.getOrCreateCategory(Component.translatable("deeprosegold.configuration.title"));

        general.addEntry(e.startDoubleField(name("sonic_counter_chance"), DrgConfig.sonicCounterChance).setDefaultValue(0.25)
                .setMin(0.0).setMax(1.0).setTooltip(tip("sonic_counter_chance")).setSaveConsumer(v -> DrgConfig.sonicCounterChance = v).build());
        general.addEntry(e.startDoubleField(name("sonic_counter_damage"), DrgConfig.sonicCounterDamage).setDefaultValue(6.0)
                .setMin(0.0).setMax(100.0).setTooltip(tip("sonic_counter_damage")).setSaveConsumer(v -> DrgConfig.sonicCounterDamage = v).build());
        general.addEntry(e.startIntField(name("sonic_counter_cooldown"), DrgConfig.sonicCounterCooldown).setDefaultValue(60)
                .setMin(0).setMax(1200).setTooltip(tip("sonic_counter_cooldown")).setSaveConsumer(v -> DrgConfig.sonicCounterCooldown = v).build());
        general.addEntry(e.startBooleanToggle(name("echolocation"), DrgConfig.echolocation).setDefaultValue(true)
                .setTooltip(tip("echolocation")).setSaveConsumer(v -> DrgConfig.echolocation = v).build());
        general.addEntry(e.startBooleanToggle(name("echolocation_sneak_only"), DrgConfig.echolocationSneakOnly).setDefaultValue(false)
                .setTooltip(tip("echolocation_sneak_only")).setSaveConsumer(v -> DrgConfig.echolocationSneakOnly = v).build());
        general.addEntry(e.startDoubleField(name("echolocation_range"), DrgConfig.echolocationRange).setDefaultValue(32.0)
                .setMin(4.0).setMax(64.0).setTooltip(tip("echolocation_range")).setSaveConsumer(v -> DrgConfig.echolocationRange = v).build());
        general.addEntry(e.startDoubleField(name("echolocation_full_glow"), DrgConfig.echolocationFullGlow).setDefaultValue(8.0)
                .setMin(0.0).setMax(64.0).setTooltip(tip("echolocation_full_glow")).setSaveConsumer(v -> DrgConfig.echolocationFullGlow = v).build());
        general.addEntry(e.startIntField(name("heartbeat_interval"), DrgConfig.heartbeatInterval).setDefaultValue(100)
                .setMin(20).setMax(1200).setTooltip(tip("heartbeat_interval")).setSaveConsumer(v -> DrgConfig.heartbeatInterval = v).build());
        general.addEntry(e.startBooleanToggle(name("set_bonus_effect"), DrgConfig.setBonusEffect).setDefaultValue(true)
                .setTooltip(tip("set_bonus_effect")).setSaveConsumer(v -> DrgConfig.setBonusEffect = v).build());

        return builder.build();
    }
}
