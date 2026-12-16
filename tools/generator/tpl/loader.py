# Loader-specific Java. f-strings: {{ }} are literal braces.
from mods import TOOLS, ARMOR, SPEAR

def mod_items(L, m, MOD, P, U, ver):
    """ModItems for loader L ('neoforge'|'fabric'). P = item prefix (deep_rose), U = upper (DEEP_ROSE)."""
    new3 = ver == 'mc/26.3'
    neo = L == 'neoforge'
    def reg(field, typ, name, body):
        if neo: return f'    public static final DeferredItem<{typ}> {field} = ITEMS.registerItem("{name}",\n            properties -> {body});'
        return f'    public static final {typ} {field} = registerItem("{name}",\n            properties -> {body});'
    T = f'ModToolTiers.{U}_GOLD'
    out = []
    out.append(reg(f'{U}_GOLD_INGOT', 'Item', f'{P}_gold_ingot', 'new Item(properties)'))
    out.append(reg(f'{U}_SMITHING_TEMPLATE', 'Item', f'{P}_smithing_template',
        f'new Item(properties.rarity(Rarity.RARE))'))
    out.append(f'\n    // ---- Tools ---- (diamond mining level, durability and damage; rose gold speed and enchantability)')
    out.append(reg(f'{U}_GOLDEN_SWORD', 'Item', f'{P}_golden_sword', f'new Item(properties.sword({T}, 3.0F, -2.4F))'))
    out.append(f'    // Spear: the rose golden spear\'s timings for now (placeholder until the final numbers are picked).')
    out.append(reg(f'{U}_GOLDEN_SPEAR', 'Item', f'{P}_golden_spear', f'new Item(properties.spear({T}, {SPEAR[ver]}))'))
    out.append(reg(f'{U}_GOLDEN_PICKAXE', 'Item', f'{P}_golden_pickaxe', f'new Item(properties.pickaxe({T}, 1.0F, -2.8F))'))
    for tool, cls, dmg, spd in [('shovel','ShovelItem','1.5F','-3.0F'),('axe','AxeItem','5.0F','-3.0F'),('hoe','HoeItem','-3.0F','0.0F')]:
        if new3: out.append(reg(f'{U}_GOLDEN_{tool.upper()}', 'Item', f'{P}_golden_{tool}', f'new Item(properties.{tool}({T}, {dmg}, {spd}))'))
        else: out.append(reg(f'{U}_GOLDEN_{tool.upper()}', cls, f'{P}_golden_{tool}', f'new {cls}({T}, {dmg}, {spd}, properties)'))
    out.append(f'''
    // Armor tooltip naming the full-set bonus.
    private static final ItemLore SET_BONUS = new ItemLore(List.of(
            Component.translatable("item.{MOD}.armor.set_bonus").withStyle(style -> style.withColor(ChatFormatting.LIGHT_PURPLE).withItalic(false))));

    // ---- Armor ---- (diamond armor + toughness, rose gold enchantability; full set = the set bonus)''')
    for a in ARMOR:
        out.append(reg(f'{U}_GOLDEN_{a.upper()}', 'Item', f'{P}_golden_{a}',
            f'new Item(properties.humanoidArmor(ModArmorMaterials.{U}_GOLD_ARMOR_MATERIAL, ArmorType.{a.upper()})\n                    .component(DataComponents.LORE, SET_BONUS))'))
    out.append(f'\n    // ---- Horse and nautilus armor ---- (diamond-level; worn by a mount it gives the mount and its rider the set bonus)')
    for kind in ['horse', 'nautilus']:
        out.append(reg(f'{U}_GOLDEN_{kind.upper()}_ARMOR', 'Item', f'{P}_golden_{kind}_armor',
            f'new Item(properties.{kind}Armor(ModArmorMaterials.{U}_GOLD_ARMOR_MATERIAL)\n                    .component(DataComponents.LORE, SET_BONUS))'))
    tools_imp = '' if new3 else 'import net.minecraft.world.item.AxeItem;\nimport net.minecraft.world.item.HoeItem;\nimport net.minecraft.world.item.ShovelItem;\n'
    if neo:
        head = f'''package net.igobyjake.{MOD}.item;

import net.igobyjake.{MOD}.{MOD};
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
{tools_imp}import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.item.equipment.ArmorType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.List;

public class ModItems {{
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems({MOD}.MOD_ID);

    // ---- Materials ----'''
        tail = f'''
    public static void register(IEventBus eventBus) {{
        ITEMS.register(eventBus);
    }}
}}
'''
    else:
        head = f'''package net.igobyjake.{MOD}.item;

import net.igobyjake.{MOD}.{MOD};
import net.minecraft.ChatFormatting;
import net.minecraft.core.Registry;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
{tools_imp}import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.component.ItemLore;
import net.minecraft.world.item.equipment.ArmorType;

import java.util.List;
import java.util.function.Function;

public class ModItems {{
    // ---- Materials ----'''
        tail = f'''
    private static <T extends Item> T registerItem(String name, Function<Item.Properties, T> function) {{
        Identifier id = Identifier.fromNamespaceAndPath({MOD}.MOD_ID, name);
        return Registry.register(BuiltInRegistries.ITEM, id,
                function.apply(new Item.Properties().setId(ResourceKey.create(Registries.ITEM, id))));
    }}

    public static void registerModItems() {{
        {MOD}.LOGGER.info("Registering items for " + {MOD}.MOD_ID);
    }}
}}
'''
    return head + '\n' + '\n'.join(out) + '\n' + tail

def item_fields(U):
    f = [f'{U}_GOLD_INGOT', f'{U}_SMITHING_TEMPLATE', f'{U}_GOLDEN_SWORD', f'{U}_GOLDEN_SPEAR', f'{U}_GOLDEN_PICKAXE',
         f'{U}_GOLDEN_SHOVEL', f'{U}_GOLDEN_AXE', f'{U}_GOLDEN_HOE'] + [f'{U}_GOLDEN_{a.upper()}' for a in ARMOR] + [f'{U}_GOLDEN_HORSE_ARMOR', f'{U}_GOLDEN_NAUTILUS_ARMOR']
    return f

def neo_tabs(m, MOD, U):
    acc = '\n'.join(f'                        output.accept(ModItems.{x});' for x in item_fields(U))
    return f'''package net.igobyjake.{MOD}.item;

import net.igobyjake.{MOD}.{MOD};
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.function.Supplier;

public class ModCreativeModeTabs {{
    public static final DeferredRegister<CreativeModeTab> CREATIVE_MODE_TAB =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, {MOD}.MOD_ID);

    public static final Supplier<CreativeModeTab> TAB = CREATIVE_MODE_TAB.register("{m['prefix']}_gold_tab",
            () -> CreativeModeTab.builder().icon(() -> new ItemStack(ModItems.{U}_GOLD_INGOT.get()))
                    .title(Component.translatable("itemgroup.{MOD}.{m['prefix']}_gold_group"))
                    .displayItems((parameters, output) -> {{
{acc}
                    }}).build());

    public static void register(IEventBus eventBus) {{
        CREATIVE_MODE_TAB.register(eventBus);
    }}
}}
'''

def fabric_groups(m, MOD, U, wrg_groups_src):
    """Fabric item group: reuse WRG's file for the version-specific API, swap the contents."""
    s = wrg_groups_src
    import re
    s = s.replace('witherrosegold', MOD)
    s = re.sub(r'(\s*output\.accept\(ModItems\.\w+\);)+', '\n' + '\n'.join(f'                        output.accept(ModItems.{x});' for x in item_fields(U)), s, count=1)
    s = s.replace('WITHER_ROSE_GOLD_GROUP', 'GROUP').replace('wither_rose_gold_group', f'{m["prefix"]}_gold_group')
    s = s.replace('ModItems.WITHER_ROSE_GOLD_INGOT', f'ModItems.{U}_GOLD_INGOT')
    assert 'WITHER' not in s and 'wither' not in s, s
    return s

def neo_effects(MOD, pot):
    C, pid, cls, nm, rg = pot['id'].upper(), pot['id'], pot['cls'], pot['name'], pot['reagent'].replace('_', ' ')
    dv = f'''
    // {nm}: the set bonus without the armor.
    public static final DeferredHolder<MobEffect, MobEffect> {C} = MOB_EFFECTS.register("{pid}", {cls}::new);

    // Potion of {nm}: awkward potion + {rg}; redstone makes it last longer (times like night vision).
    public static final DeferredRegister<Potion> POTIONS = DeferredRegister.create(Registries.POTION, {MOD}.MOD_ID);
    public static final DeferredHolder<Potion, Potion> {C}_POTION = POTIONS.register("{pid}",
            () -> new Potion("{pid}", new MobEffectInstance({C}, 3600)));
    public static final DeferredHolder<Potion, Potion> LONG_{C}_POTION = POTIONS.register("long_{pid}",
            () -> new Potion("{pid}", new MobEffectInstance({C}, 9600)));
'''
    dv_imp = 'import net.minecraft.world.effect.MobEffectInstance;\nimport net.minecraft.world.item.alchemy.Potion;\n'
    dv_reg = '\n        POTIONS.register(eventBus);'
    return f'''package net.igobyjake.{MOD}.effect;

import net.igobyjake.{MOD}.{MOD};
import net.minecraft.core.registries.Registries;
import net.minecraft.world.effect.MobEffect;
{dv_imp}import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;

public class ModEffects {{
    public static final DeferredRegister<MobEffect> MOB_EFFECTS = DeferredRegister.create(Registries.MOB_EFFECT, {MOD}.MOD_ID);

    // Shown while wearing the full set (icon: textures/mob_effect/<id>.png).
    public static final DeferredHolder<MobEffect, MobEffect> SET_BONUS = MOB_EFFECTS.register(SetBonus.EFFECT_ID.getPath(), SetBonusEffect::new);
{dv}
    public static void register(IEventBus eventBus) {{
        MOB_EFFECTS.register(eventBus);{dv_reg}
    }}
}}
'''

def fabric_effects(MOD, pot):
    C, pid, cls, nm, rg = pot['id'].upper(), pot['id'], pot['cls'], pot['name'], pot['reagent'].replace('_', ' ')
    dv = f'''
    // {nm}: the set bonus without the armor.
    public static final Holder<MobEffect> {C} =
            Registry.registerForHolder(BuiltInRegistries.MOB_EFFECT, Identifier.fromNamespaceAndPath({MOD}.MOD_ID, "{pid}"), new {cls}());

    // Potion of {nm}: awkward potion + {rg}; redstone makes it last longer (times like night vision).
    public static final Holder<Potion> {C}_POTION = Registry.registerForHolder(BuiltInRegistries.POTION,
            Identifier.fromNamespaceAndPath({MOD}.MOD_ID, "{pid}"), new Potion("{pid}", new MobEffectInstance({C}, 3600)));
    public static final Holder<Potion> LONG_{C}_POTION = Registry.registerForHolder(BuiltInRegistries.POTION,
            Identifier.fromNamespaceAndPath({MOD}.MOD_ID, "long_{pid}"), new Potion("{pid}", new MobEffectInstance({C}, 9600)));
'''
    dv_imp = 'import net.minecraft.resources.Identifier;\nimport net.minecraft.world.effect.MobEffectInstance;\nimport net.minecraft.world.item.alchemy.Potion;\n'
    return f'''package net.igobyjake.{MOD}.effect;

import net.igobyjake.{MOD}.{MOD};
import net.minecraft.core.Holder;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.effect.MobEffect;
{dv_imp}
public class ModEffects {{
    // Shown while wearing the full set (icon: textures/mob_effect/<id>.png).
    public static final Holder<MobEffect> SET_BONUS =
            Registry.registerForHolder(BuiltInRegistries.MOB_EFFECT, SetBonus.EFFECT_ID, new SetBonusEffect());
{dv}
    public static void registerModEffects() {{
        {MOD}.LOGGER.info("Registering effects for " + {MOD}.MOD_ID);
    }}
}}
'''

def neo_main(m, MOD, kind, cfg_file, br='mc/26.3'):
    if kind == 'deep':
        hook_imp = 'import net.igobyjake.{MOD}.effect.SonicCounter;\nimport net.neoforged.neoforge.event.entity.living.LivingDamageEvent;\n'.format(MOD=MOD)
        hook_reg = '        NeoForge.EVENT_BUS.addListener(' + MOD + '::afterDamage);\n'
        hook_fn = f'''
    // Sonic counter: after the hit landed (not when a shield blocked all of it).
    private static void afterDamage(LivingDamageEvent.Post event) {{
        if (event.getOriginalDamage() > event.getBlockedDamage()) {{
            SonicCounter.afterHurt(event.getEntity(), event.getSource());
        }}
    }}
'''
    else:
        hook_imp = 'import net.igobyjake.{MOD}.effect.Deflect;\nimport net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;\n'.format(MOD=MOD)
        hook_reg = '        NeoForge.EVENT_BUS.addListener(' + MOD + '::onIncomingDamage);\n'
        hook_fn = f'''
    // Deflect: decided before any damage is applied; a deflected hit is cancelled completely.
    private static void onIncomingDamage(LivingIncomingDamageEvent event) {{
        if (Deflect.tryDeflect(event.getEntity(), event.getSource())) event.setCanceled(true);
    }}
'''
    if br != 'mc/26.3':   # 26.3 brews from data/<mod>/recipe/brewing instead
        pot = m['potion']; C = pot['id'].upper()
        hook_imp += 'import net.minecraft.world.item.Items;\nimport net.minecraft.world.item.alchemy.Potions;\nimport net.neoforged.neoforge.event.brewing.RegisterBrewingRecipesEvent;\n'
        hook_reg += '        NeoForge.EVENT_BUS.addListener(' + MOD + '::brewing);\n'
        hook_fn = f'''
    // Potion of {pot['name']} (splash and lingering versions come from the usual gunpowder / dragon's breath).
    private static void brewing(RegisterBrewingRecipesEvent event) {{
        event.getBuilder().addMix(Potions.AWKWARD, Items.{pot['reagent'].upper()}, ModEffects.{C}_POTION);
        event.getBuilder().addMix(ModEffects.{C}_POTION, Items.REDSTONE, ModEffects.LONG_{C}_POTION);
    }}
''' + hook_fn
    return f'''package net.igobyjake.{MOD};

import com.mojang.logging.LogUtils;
import net.igobyjake.{MOD}.config.ModConfigs;
import net.igobyjake.{MOD}.effect.ModEffects;
import net.igobyjake.{MOD}.effect.SetBonus;
{hook_imp}import net.igobyjake.{MOD}.item.ModCreativeModeTabs;
import net.igobyjake.{MOD}.item.ModItems;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import org.slf4j.Logger;

// {m['name']}: a sister mod of Rose Gold Equipment (which must be installed too).
// The value here should match an entry in the META-INF/neoforge.mods.toml file
@Mod({MOD}.MOD_ID)
public class {MOD} {{
    public static final String MOD_ID = "{MOD}";
    public static final Logger LOGGER = LogUtils.getLogger();

    public {MOD}(IEventBus modEventBus, ModContainer modContainer) {{
        ModConfigs.register(modEventBus, modContainer);   // settings ({cfg_file})
        ModItems.register(modEventBus);
        ModEffects.register(modEventBus);
        ModCreativeModeTabs.register(modEventBus);

{hook_reg}        NeoForge.EVENT_BUS.addListener({MOD}::playerTick);
    }}

    // "{m['effect_name']}" effect while the full set is worn (checked twice a second).
    private static void playerTick(PlayerTickEvent.Post event) {{
        if (!event.getEntity().level().isClientSide() && event.getEntity().tickCount % SetBonus.CHECK_TICKS == 0) {{
            SetBonus.update(event.getEntity());
        }}
    }}
{hook_fn}}}
'''

def neo_client(m, MOD, kind):
    U = m['prefix'].upper()
    cls, what = ('Echolocation', 'Echolocation runs on the client every tick (see client/Echolocation).') if kind == 'deep' else \
                ('SneakCreak', 'The quiet creak when you start sneaking in the full set (see client/SneakCreak).')
    return f'''package net.igobyjake.{MOD};

import net.igobyjake.{MOD}.client.{cls};
import net.minecraft.client.Minecraft;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.gui.ConfigurationScreen;
import net.neoforged.neoforge.client.gui.IConfigScreenFactory;
import net.igobyjake.{MOD}.client.ArmorShine;
import net.igobyjake.{MOD}.client.PulloutShine;
import net.igobyjake.{MOD}.item.ModItems;
import net.neoforged.neoforge.client.event.RegisterRangeSelectItemModelPropertyEvent;
import net.minecraft.client.resources.model.EquipmentClientInfo;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;

// Client only: the "Config" button in the Mods list opens NeoForge's built-in settings screen
// (config/ModConfigs + lang {MOD}.configuration.*).
@Mod(value = {MOD}.MOD_ID, dist = Dist.CLIENT)
@EventBusSubscriber(modid = {MOD}.MOD_ID, value = Dist.CLIENT)
public class {MOD}client {{
    public {MOD}client(ModContainer container) {{
        container.registerExtensionPoint(IConfigScreenFactory.class, ConfigurationScreen::new);
    }}

    // {what}
    @SubscribeEvent
    public static void clientTick(ClientTickEvent.Post event) {{
        {cls}.tick(Minecraft.getInstance());
        PulloutShine.tick(Minecraft.getInstance());
    }}

    // The tools' pull-out shine (see client/PulloutShine): the item model property, and its tick below.
    @SubscribeEvent
    public static void pulloutProperty(RegisterRangeSelectItemModelPropertyEvent event) {{
        event.register(PulloutShine.ID, PulloutShine.MAP_CODEC);
    }}

    // The worn armor's shine wave (see client/ArmorShine).
    @SubscribeEvent
    public static void armorShine(RegisterClientExtensionsEvent event) {{
        event.registerItem(new IClientItemExtensions() {{
            @Override
            public Identifier getArmorTexture(ItemStack stack, EquipmentClientInfo.LayerType type, EquipmentClientInfo.Layer layer, Identifier _default) {{
                return ArmorShine.texture(_default);
            }}
        }}, ModItems.{U}_GOLDEN_HELMET.get(), ModItems.{U}_GOLDEN_CHESTPLATE.get(),
           ModItems.{U}_GOLDEN_LEGGINGS.get(), ModItems.{U}_GOLDEN_BOOTS.get());
    }}
}}
'''

def fabric_main(m, MOD, U, kind, sources, br='mc/26.3'):
    if kind == 'deep':
        hook = '''        // Sonic counter after a hit lands (shared code in effect/SonicCounter).
        ServerLivingEntityEvents.AFTER_DAMAGE.register((entity, source, baseDamage, damageTaken, blocked) -> {
            if (!blocked) SonicCounter.afterHurt(entity, source);
        });'''
        imp = f'import net.igobyjake.{MOD}.effect.SonicCounter;\n'
    else:
        hook = '''        // Deflect: returning false cancels the hit before any damage (shared code in effect/Deflect).
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity, source, amount) -> !Deflect.tryDeflect(entity, source));'''
        imp = f'import net.igobyjake.{MOD}.effect.Deflect;\n'
    if br != 'mc/26.3':   # 26.3 brews from data/<mod>/recipe/brewing instead
        pot = m['potion']; C = pot['id'].upper()
        fb = 'FabricBrewingRecipeRegistryBuilder' if br == 'mc/1.21.11' else 'FabricPotionBrewingBuilder'   # renamed in 26.1
        hook += f'''

        // Potion of {pot['name']} (splash and lingering versions come from the usual gunpowder / dragon's breath).
        {fb}.BUILD.register(builder -> {{
            builder.addMix(Potions.AWKWARD, Items.{pot['reagent'].upper()}, ModEffects.{C}_POTION);
            builder.addMix(ModEffects.{C}_POTION, Items.REDSTONE, ModEffects.LONG_{C}_POTION);
        }});'''
        imp += f'import net.fabricmc.fabric.api.registry.{fb};\nimport net.minecraft.world.item.Items;\nimport net.minecraft.world.item.alchemy.Potions;\n'
    keys = '\n'.join(f'    private static final ResourceKey<LootTable> {t.split("/")[0].upper()}_{t.split("/")[1].upper()} =\n            ResourceKey.create(Registries.LOOT_TABLE, Identifier.withDefaultNamespace("{t}"));' for t,_ in sources)
    mods_ = []
    for t, ch in sources:
        k = f'{t.split("/")[0].upper()}_{t.split("/")[1].upper()}'
        n = round(ch * 100); miss = 100 - n
        entry = f'LootItem.lootTableItem(ModItems.{U}_SMITHING_TEMPLATE).setWeight({n})'
        pool = f'LootPool.lootPool().add({entry})' + (f'.add(EmptyLootItem.emptyItem().setWeight({miss}))' if miss else '')
        mods_.append(f'            if (key.equals({k})) tableBuilder.withPool({pool});   // {n}%')
    return f'''package net.igobyjake.{MOD};

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.loot.v3.LootTableEvents;
import net.igobyjake.{MOD}.config.ConfigFile;
{imp}import net.igobyjake.{MOD}.effect.ModEffects;
import net.igobyjake.{MOD}.effect.SetBonus;
import net.igobyjake.{MOD}.item.ModItemGroups;
import net.igobyjake.{MOD}.item.ModItems;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.storage.loot.LootPool;
import net.minecraft.world.level.storage.loot.LootTable;
import net.minecraft.world.level.storage.loot.entries.EmptyLootItem;
import net.minecraft.world.level.storage.loot.entries.LootItem;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

// {m['name']}: a sister mod of Rose Gold Equipment (which must be installed too).
public class {MOD} implements ModInitializer {{
    public static final String MOD_ID = "{MOD}";
    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);
{keys}

    @Override
    public void onInitialize() {{
        ConfigFile.load();   // settings (config/{MOD}.json)
        ModItems.registerModItems();
        ModEffects.registerModEffects();
        ModItemGroups.registerItemGroups();

{hook}

        // "{m['effect_name']}" effect while the full set is worn (checked twice a second).
        ServerTickEvents.END_SERVER_TICK.register(server -> {{
            if (server.getTickCount() % SetBonus.CHECK_TICKS == 0) {{
                server.getPlayerList().getPlayers().forEach(SetBonus::update);
            }}
        }});

        // Where the smithing template is found. Adds a pool to those loot tables as they load instead of
        // replacing the files, so other mods' changes to them still work.
        LootTableEvents.MODIFY.register((key, tableBuilder, source, registries) -> {{
{chr(10).join(mods_)}
        }});
    }}
}}
'''

def fabric_client(m, MOD, kind):
    if kind == 'deep':
        return f'''package net.igobyjake.{MOD};

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.igobyjake.{MOD}.client.Echolocation;
import net.igobyjake.{MOD}.client.PulloutShine;
import net.minecraft.client.renderer.item.properties.numeric.RangeSelectItemModelProperties;

// Client only: echolocation runs every client tick (see client/Echolocation).
public class {MOD}client implements ClientModInitializer {{
    @Override
    public void onInitializeClient() {{
        ClientTickEvents.END_CLIENT_TICK.register(Echolocation::tick);
        // The tools' pull-out shine (see client/PulloutShine).
        RangeSelectItemModelProperties.ID_MAPPER.put(PulloutShine.ID, PulloutShine.MAP_CODEC);
        ClientTickEvents.END_CLIENT_TICK.register(PulloutShine::tick);
    }}
}}
'''
    return f'''package net.igobyjake.{MOD};

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.igobyjake.{MOD}.client.SneakCreak;
import net.igobyjake.{MOD}.client.PulloutShine;
import net.minecraft.client.renderer.item.properties.numeric.RangeSelectItemModelProperties;

// Client only: the quiet creak when you start sneaking in the full set (see client/SneakCreak).
public class {MOD}client implements ClientModInitializer {{
    @Override
    public void onInitializeClient() {{
        ClientTickEvents.END_CLIENT_TICK.register(SneakCreak::tick);
        // The tools' pull-out shine (see client/PulloutShine).
        RangeSelectItemModelProperties.ID_MAPPER.put(PulloutShine.ID, PulloutShine.MAP_CODEC);
        ClientTickEvents.END_CLIENT_TICK.register(PulloutShine::tick);
    }}
}}
'''
