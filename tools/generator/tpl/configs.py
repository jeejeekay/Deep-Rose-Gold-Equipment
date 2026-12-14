# Generates the config classes from the per-mod field table.
def camel(k):
    p = k.split('_'); return p[0] + ''.join(x.capitalize() for x in p[1:])
def jlit(t, v):
    if t == 'bool': return 'true' if v else 'false'
    if t == 'int': return str(v)
    return repr(float(v))
JT = {'bool': 'boolean', 'int': 'int', 'double': 'double'}

def values_class(m, MOD, Mod):
    lines = []
    for k,t,d,lo,hi,name,tip in m['configs']:
        lines.append(f'    /** {tip} */\n    public static {JT[t]} {camel(k)} = {jlit(t,d)};')
    return f'''package net.igobyjake.{MOD}.config;

/**
 * {m['name']}'s settings, as plain values the rest of the mod reads every time it uses them,
 * so changes apply straight away (no restart).
 *
 * The loader keeps these up to date: NeoForge from its config file in config/ (and its built-in
 * config screen), Fabric from config/{MOD}.json (and the Mod Menu + Cloth Config screen).
 *
 * Vanilla-only (same file on Fabric and NeoForge).
 */
public final class {Mod}Config {{
{chr(10).join(lines)}

    private {Mod}Config() {{}}
}}
'''

def neo_configs(m, MOD, Mod, cfg_type, file_note):
    decl, defs, apply_ = [], [], []
    V = {'bool': 'BooleanValue', 'int': 'IntValue', 'double': 'DoubleValue'}
    for k,t,d,lo,hi,name,tip in m['configs']:
        U = k.upper()
        decl.append(f'    private static final ModConfigSpec.{V[t]} {U};')
        if t == 'bool':
            defs.append(f'        {U} = builder.comment("{tip}").translation("{MOD}.configuration.{k}")\n                .define("{k}", {jlit(t,d)});')
        else:
            defs.append(f'        {U} = builder.comment("{tip}").translation("{MOD}.configuration.{k}")\n                .defineInRange("{k}", {jlit(t,d)}, {jlit(t,lo)}, {jlit(t,hi)});')
        apply_.append(f'        {Mod}Config.{camel(k)} = {U}.get();')
    tip_esc = lambda s: s.replace('"', '\\"')
    defs = [x for x in defs]
    return f'''package net.igobyjake.{MOD}.config;

import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.fml.event.config.ModConfigEvent;
import net.neoforged.neoforge.common.ModConfigSpec;

/**
 * NeoForge side of the settings: {file_note}, also editable in game from
 * Mods -> {m['name']} -> Config (NeoForge draws that screen for us). Whenever the file is
 * loaded or changed, the values are copied into {Mod}Config.
 */
public final class ModConfigs {{
    public static final ModConfigSpec SPEC;
{chr(10).join(decl)}

    static {{
        ModConfigSpec.Builder builder = new ModConfigSpec.Builder();
{chr(10).join(defs)}
        SPEC = builder.build();
    }}

    private ModConfigs() {{}}

    public static void register(IEventBus modEventBus, ModContainer container) {{
        container.registerConfig(ModConfig.Type.{cfg_type}, SPEC);
        // These only fire for this mod's own config file.
        modEventBus.addListener(ModConfigEvent.Loading.class, event -> apply());
        modEventBus.addListener(ModConfigEvent.Reloading.class, event -> apply());
    }}

    private static void apply() {{
{chr(10).join(apply_)}
    }}
}}
'''

def fabric_configfile(m, MOD, Mod):
    load, save = [], []
    for k,t,d,lo,hi,name,tip in m['configs']:
        c = camel(k)
        if t == 'bool': load.append(f'                {Mod}Config.{c} = bool(json, "{k}", {Mod}Config.{c});')
        elif t == 'int': load.append(f'                {Mod}Config.{c} = (int) clamp(json, "{k}", {Mod}Config.{c}, {lo}, {hi});')
        else: load.append(f'                {Mod}Config.{c} = clamp(json, "{k}", {Mod}Config.{c}, {lo}, {hi});')
        save.append(f'        json.addProperty("{k}", {Mod}Config.{c});')
    return f'''package net.igobyjake.{MOD}.config;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.fabricmc.loader.api.FabricLoader;
import net.igobyjake.{MOD}.{MOD};

import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Fabric side of the settings: config/{MOD}.json. Loaded at startup; edited in game through
 * Mod Menu + Cloth Config if they're installed (see ClothConfigScreen). Changes apply straight away.
 */
public final class ConfigFile {{
    private static final Path PATH = FabricLoader.getInstance().getConfigDir().resolve("{MOD}.json");
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();

    private ConfigFile() {{}}

    public static void load() {{
        try {{
            if (Files.exists(PATH)) {{
                JsonObject json = JsonParser.parseString(Files.readString(PATH)).getAsJsonObject();
{chr(10).join(load)}
            }}
        }} catch (Exception e) {{
            {MOD}.LOGGER.warn("Couldn't read " + PATH + ", using defaults", e);
        }}
        save();   // writes the file the first time, and adds any settings that are missing
    }}

    public static void save() {{
        JsonObject json = new JsonObject();
        json.addProperty("_comment", "{m['name']} settings. Chances are 0-1, cooldowns/intervals are in ticks (20 = 1 second), ranges in blocks.");
{chr(10).join(save)}
        try {{
            Files.createDirectories(PATH.getParent());
            Files.writeString(PATH, GSON.toJson(json));
        }} catch (Exception e) {{
            {MOD}.LOGGER.warn("Couldn't write " + PATH, e);
        }}
    }}

    private static double clamp(JsonObject json, String key, double fallback, double min, double max) {{
        return json.has(key) ? Math.max(min, Math.min(max, json.get(key).getAsDouble())) : fallback;
    }}

    private static boolean bool(JsonObject json, String key, boolean fallback) {{
        return json.has(key) ? json.get(key).getAsBoolean() : fallback;
    }}
}}
'''

def cloth(m, MOD, Mod):
    rows = []
    for k,t,d,lo,hi,name,tip in m['configs']:
        c = camel(k)
        if t == 'bool':
            rows.append(f'        general.addEntry(e.startBooleanToggle(name("{k}"), {Mod}Config.{c}).setDefaultValue({jlit(t,d)})\n                .setTooltip(tip("{k}")).setSaveConsumer(v -> {Mod}Config.{c} = v).build());')
        elif t == 'int':
            rows.append(f'        general.addEntry(e.startIntField(name("{k}"), {Mod}Config.{c}).setDefaultValue({jlit(t,d)})\n                .setMin({lo}).setMax({hi}).setTooltip(tip("{k}")).setSaveConsumer(v -> {Mod}Config.{c} = v).build());')
        else:
            rows.append(f'        general.addEntry(e.startDoubleField(name("{k}"), {Mod}Config.{c}).setDefaultValue({jlit(t,d)})\n                .setMin({jlit(t,lo)}).setMax({jlit(t,hi)}).setTooltip(tip("{k}")).setSaveConsumer(v -> {Mod}Config.{c} = v).build());')
    return f'''package net.igobyjake.{MOD}.config;

import me.shedaniel.clothconfig2.api.ConfigBuilder;
import me.shedaniel.clothconfig2.api.ConfigCategory;
import me.shedaniel.clothconfig2.api.ConfigEntryBuilder;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/** The in-game settings screen on Fabric, drawn by Cloth Config. Only loaded when Cloth Config is installed. */
public final class ClothConfigScreen {{
    private ClothConfigScreen() {{}}

    private static Component name(String key) {{
        return Component.translatable("{MOD}.configuration." + key);
    }}

    private static Component tip(String key) {{
        return Component.translatable("{MOD}.configuration." + key + ".tooltip");
    }}

    public static Screen create(Screen parent) {{
        ConfigBuilder builder = ConfigBuilder.create()
                .setParentScreen(parent)
                .setTitle(Component.translatable("{MOD}.configuration.title"))
                .setSavingRunnable(ConfigFile::save);
        ConfigEntryBuilder e = builder.entryBuilder();
        ConfigCategory general = builder.getOrCreateCategory(Component.translatable("{MOD}.configuration.title"));

{chr(10).join(rows)}

        return builder.build();
    }}
}}
'''

def modmenu(m, MOD):
    return f'''package net.igobyjake.{MOD}.config;

import com.terraformersmc.modmenu.api.ConfigScreenFactory;
import com.terraformersmc.modmenu.api.ModMenuApi;
import net.fabricmc.loader.api.FabricLoader;

/**
 * Adds a "Config" button to {m['name']} in Mod Menu (the "modmenu" entrypoint in
 * fabric.mod.json; only used when Mod Menu is installed). The screen itself needs Cloth Config.
 */
public class ModMenuIntegration implements ModMenuApi {{
    @Override
    public ConfigScreenFactory<?> getModConfigScreenFactory() {{
        if (!FabricLoader.getInstance().isModLoaded("cloth-config")) return ModMenuApi.super.getModConfigScreenFactory();
        return ClothConfigScreen::create;
    }}
}}
'''
