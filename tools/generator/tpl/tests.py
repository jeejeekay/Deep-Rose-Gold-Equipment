def checks(m, MOD, Mod, P, kind, br='mc/26.3'):
    extra_imp = ''
    if kind == 'deep':
        extra = f'''
    /** With the chance at 100% and no cooldown, hitting a zombie in the full set booms the attacker. */
    public static void sonicCounter(GameTestHelper h) {{
        LivingEntity victim = armoredZombie(h, new BlockPos(3, 1, 3));
        LivingEntity attacker = (LivingEntity) h.spawn(entity("minecraft", "zombie"), new BlockPos(6, 1, 3));
        attacker.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.LEATHER_HELMET));   // so daylight can't hurt it
        double chance = DrgConfig.sonicCounterChance;
        int cooldown = DrgConfig.sonicCounterCooldown;
        DrgConfig.sonicCounterChance = 1.0;
        DrgConfig.sonicCounterCooldown = 0;
        try {{
            victim.hurtServer(h.getLevel(), h.getLevel().damageSources().mobAttack(attacker), 1.0F);
        }} finally {{
            DrgConfig.sonicCounterChance = chance;
            DrgConfig.sonicCounterCooldown = cooldown;
        }}
        h.assertTrue(attacker.getHealth() < attacker.getMaxHealth(), "the attacker wasn't hit by the sonic counter");
        victim.discard();
        attacker.discard();
        h.succeed();
    }}
'''
        extra_imp = f'import net.igobyjake.{MOD}.config.DrgConfig;\n'
        names = ['setBonus','sonicCounter','potionBrews','showcaseLoads']
    else:
        extra = f'''
    /** At 100% a hit does nothing at all; at 0% it hurts normally. */
    public static void deflect(GameTestHelper h) {{
        LivingEntity victim = armoredZombie(h, new BlockPos(3, 1, 3));
        LivingEntity attacker = (LivingEntity) h.spawn(entity("minecraft", "zombie"), new BlockPos(6, 1, 3));
        double chance = CrgConfig.deflectChance;
        try {{
            CrgConfig.deflectChance = 1.0;
            victim.hurtServer(h.getLevel(), h.getLevel().damageSources().mobAttack(attacker), 6.0F);
            h.assertTrue(victim.getHealth() == victim.getMaxHealth(), "a deflected hit still did damage");
            CrgConfig.deflectChance = 0.0;
            victim.hurtServer(h.getLevel(), h.getLevel().damageSources().mobAttack(attacker), 6.0F);
            h.assertTrue(victim.getHealth() < victim.getMaxHealth(), "with 0% deflect the hit should hurt");
        }} finally {{
            CrgConfig.deflectChance = chance;
        }}
        victim.discard();
        attacker.discard();
        h.succeed();
    }}
'''
        extra_imp = f'import net.igobyjake.{MOD}.config.CrgConfig;\n'
        names = ['setBonus','deflect','potionBrews','showcaseLoads']
    pot = m['potion']
    extra += ('\n    /** Awkward potion + @RGN@ brews @NM@ (26.3: the brewing recipe file loaded). */\n    public static void potionBrews(GameTestHelper h) {{\n        h.assertTrue(BuiltInRegistries.POTION.get(Identifier.fromNamespaceAndPath(MOD, "long_@ID@")).isPresent(), "long @nm@ potion missing");\n        ResourceKey<Recipe<?>> key = ResourceKey.create(Registries.RECIPE, Identifier.fromNamespaceAndPath(MOD, "brewing/potion_awkward_@RG@"));\n        h.assertTrue(h.getLevel().recipeAccess().byKey(key).isPresent(), "the @nm@ brewing recipe didn\'t load");\n        h.succeed();\n    }}\n' if br == 'mc/26.3' else '\n    /** Awkward potion + @RGN@ brews @NM@; redstone makes it long. */\n    public static void potionBrews(GameTestHelper h) {{\n        Holder<Potion> dv = BuiltInRegistries.POTION.get(Identifier.fromNamespaceAndPath(MOD, "@ID@")).orElseThrow();\n        Holder<Potion> ldv = BuiltInRegistries.POTION.get(Identifier.fromNamespaceAndPath(MOD, "long_@ID@")).orElseThrow();\n        PotionBrewing brewing = h.getLevel().potionBrewing();\n        ItemStack out = brewing.mix(new ItemStack(Items.@RGU@), PotionContents.createItemStack(Items.POTION, Potions.AWKWARD));\n        h.assertTrue(out.getOrDefault(DataComponents.POTION_CONTENTS, PotionContents.EMPTY).is(dv), "awkward + @RGN@ didn\'t make @nm@");\n        ItemStack longer = brewing.mix(new ItemStack(Items.REDSTONE), out);\n        h.assertTrue(longer.getOrDefault(DataComponents.POTION_CONTENTS, PotionContents.EMPTY).is(ldv), "@nm@ + redstone didn\'t make the long one");\n        h.succeed();\n    }}\n').format().replace('@ID@', pot['id']).replace('@RGU@', pot['reagent'].upper()).replace('@RGN@', pot['reagent'].replace('_', ' ')).replace('@RG@', pot['reagent']).replace('@NM@', pot['name']).replace('@nm@', pot['name'].lower())
    extra_imp += ('import net.minecraft.core.registries.Registries;\nimport net.minecraft.resources.ResourceKey;\nimport net.minecraft.world.item.crafting.Recipe;\n' if br == 'mc/26.3' else
                     'import net.minecraft.core.component.DataComponents;\nimport net.minecraft.world.item.alchemy.PotionBrewing;\nimport net.minecraft.world.item.alchemy.PotionContents;\nimport net.minecraft.world.item.alchemy.Potions;\n') + 'import net.minecraft.world.item.alchemy.Potion;\n'
    src = f'''package net.igobyjake.{MOD}.gametest;

{extra_imp}import net.igobyjake.{MOD}.effect.SetBonus;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.Identifier;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * Automated in-game checks for the set bonus (recipes, trims etc. are left to manual testing).
 * Vanilla-only, so this exact file works on both Fabric and NeoForge (and needs Rose Gold Equipment
 * loaded). Each public method is one GameTest; {Mod}GameTests hooks them up per loader.
 */
public final class {Mod}Checks {{
    private static final String MOD = "{MOD}";
    private static final String[] ARMOR = {{"helmet", "chestplate", "leggings", "boots"}};
    private static final EquipmentSlot[] SLOTS = {{EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET}};

    private {Mod}Checks() {{}}

    static Item item(String namespace, String name) {{
        Item item = BuiltInRegistries.ITEM.getValue(Identifier.fromNamespaceAndPath(namespace, name));
        if (item == null || item == Items.AIR) throw new IllegalStateException("missing item " + namespace + ":" + name);
        return item;
    }}

    static EntityType<?> entity(String namespace, String name) {{
        return BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.fromNamespaceAndPath(namespace, name));
    }}

    static LivingEntity armoredZombie(GameTestHelper h, BlockPos pos) {{
        LivingEntity zombie = (LivingEntity) h.spawn(entity("minecraft", "zombie"), pos);
        for (int i = 0; i < ARMOR.length; i++) {{
            zombie.setItemSlot(SLOTS[i], new ItemStack(item(MOD, "{P}_golden_" + ARMOR[i])));
        }}
        return zombie;
    }}

    /** The full set gives the set-bonus effect; taking a piece off removes it. */
    public static void setBonus(GameTestHelper h) {{
        LivingEntity zombie = armoredZombie(h, new BlockPos(6, 1, 6));
        Holder<MobEffect> effect = BuiltInRegistries.MOB_EFFECT.get(SetBonus.EFFECT_ID).orElseThrow();
        SetBonus.update(zombie);
        h.assertTrue(zombie.hasEffect(effect), "full set should give the set-bonus effect");
        zombie.setItemSlot(EquipmentSlot.FEET, ItemStack.EMPTY);
        SetBonus.update(zombie);
        h.assertFalse(zombie.hasEffect(effect), "the effect should go away without the full set");
        // Mount armor: one piece gives the mount, and whoever rides it, the bonus.
        LivingEntity horse = (LivingEntity) h.spawn(entity("minecraft", "horse"), new BlockPos(6, 1, 6));
        h.assertFalse(SetBonus.hasBonus(horse), "a bare horse shouldn't have the bonus");
        horse.setItemSlot(EquipmentSlot.BODY, new ItemStack(item(MOD, "{P}_golden_horse_armor")));
        h.assertTrue(SetBonus.hasBonus(horse), "horse armor should give the horse the bonus");
        h.assertFalse(SetBonus.hasBonus(zombie), "no full set and not riding: no bonus");
        zombie.startRiding(horse);
        h.assertTrue(SetBonus.hasBonus(zombie), "riding an armored horse should give the rider the bonus");
        horse.discard();
        zombie.discard();
        h.succeed();
    }}
{extra}
    /** /function {MOD}:showcase exists (it parsed, so every command in it is valid). */
    public static void showcaseLoads(GameTestHelper h) {{
        h.assertTrue(h.getLevel().getServer().getFunctions().get(Identifier.fromNamespaceAndPath(MOD, "showcase")).isPresent(),
                "function {MOD}:showcase didn't load (a command in it is invalid)");
        h.succeed();
    }}
}}
'''
    return src, names

def snake(n):
    import re; return re.sub(r'([A-Z])', lambda x: '_' + x.group(1).lower(), n)

def neo_wrapper(MOD, Mod, names):
    regs = '\n'.join(f'            helper.register(id("{snake(n)}"), {Mod}Checks::{n});' for n in names)
    return f'''package net.igobyjake.{MOD}.gametest;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Registers each check in {Mod}Checks as a GameTest function. Each one also has a
 * data/{MOD}/test_instance/<name>.json saying how to run it.
 * Run them all with: gradlew runGameTestServer
 */
@EventBusSubscriber(modid = "{MOD}")
public final class {Mod}GameTests {{
    @SubscribeEvent
    public static void register(RegisterEvent event) {{
        event.register(Registries.TEST_FUNCTION, helper -> {{
{regs}
        }});
    }}

    private static Identifier id(String name) {{
        return Identifier.fromNamespaceAndPath("{MOD}", name);
    }}
}}
'''

def fabric_wrapper(MOD, Mod, names):
    ms = []
    for n in names:
        ann = '@GameTest(structure = ARENA, maxTicks = 100)' if n != 'showcaseLoads' else '@GameTest'
        ms.append(f'    {ann}\n    public void {n}(GameTestHelper helper) {{ {Mod}Checks.{n}(helper); }}\n')
    return f'''package net.igobyjake.{MOD}.gametest;

import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;

// Fabric runs every @GameTest method listed through the "fabric-gametest" entrypoint
// (src/gametest/resources/fabric.mod.json). The checks themselves are in {Mod}Checks.
public class {Mod}GameTests {{
    // An empty 13x9x13 room (src/gametest/resources/data/{MOD}/structure/arena.nbt).
    private static final String ARENA = "{MOD}:arena";

{chr(10).join(ms)}}}
'''
