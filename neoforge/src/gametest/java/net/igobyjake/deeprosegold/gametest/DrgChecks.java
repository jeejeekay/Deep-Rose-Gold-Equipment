package net.igobyjake.deeprosegold.gametest;

import net.igobyjake.deeprosegold.config.DrgConfig;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.alchemy.PotionBrewing;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.item.alchemy.Potion;
import net.igobyjake.deeprosegold.effect.SetBonus;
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
 * loaded). Each public method is one GameTest; DrgGameTests hooks them up per loader.
 */
public final class DrgChecks {
    private static final String MOD = "deeprosegold";
    private static final String[] ARMOR = {"helmet", "chestplate", "leggings", "boots"};
    private static final EquipmentSlot[] SLOTS = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};

    private DrgChecks() {}

    static Item item(String namespace, String name) {
        Item item = BuiltInRegistries.ITEM.getValue(Identifier.fromNamespaceAndPath(namespace, name));
        if (item == null || item == Items.AIR) throw new IllegalStateException("missing item " + namespace + ":" + name);
        return item;
    }

    static EntityType<?> entity(String namespace, String name) {
        return BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.fromNamespaceAndPath(namespace, name));
    }

    static LivingEntity armoredZombie(GameTestHelper h, BlockPos pos) {
        LivingEntity zombie = (LivingEntity) h.spawn(entity("minecraft", "zombie"), pos);
        for (int i = 0; i < ARMOR.length; i++) {
            zombie.setItemSlot(SLOTS[i], new ItemStack(item(MOD, "deep_rose_golden_" + ARMOR[i])));
        }
        return zombie;
    }

    /** The full set gives the set-bonus effect; taking a piece off removes it. */
    public static void setBonus(GameTestHelper h) {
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
        horse.setItemSlot(EquipmentSlot.BODY, new ItemStack(item(MOD, "deep_rose_golden_horse_armor")));
        h.assertTrue(SetBonus.hasBonus(horse), "horse armor should give the horse the bonus");
        h.assertFalse(SetBonus.hasBonus(zombie), "no full set and not riding: no bonus");
        zombie.startRiding(horse);
        h.assertTrue(SetBonus.hasBonus(zombie), "riding an armored horse should give the rider the bonus");
        horse.discard();
        zombie.discard();
        h.succeed();
    }

    /** With the chance at 100% and no cooldown, hitting a zombie in the full set booms the attacker. */
    public static void sonicCounter(GameTestHelper h) {
        LivingEntity victim = armoredZombie(h, new BlockPos(3, 1, 3));
        LivingEntity attacker = (LivingEntity) h.spawn(entity("minecraft", "zombie"), new BlockPos(6, 1, 3));
        attacker.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.LEATHER_HELMET));   // so daylight can't hurt it
        double chance = DrgConfig.sonicCounterChance;
        int cooldown = DrgConfig.sonicCounterCooldown;
        DrgConfig.sonicCounterChance = 1.0;
        DrgConfig.sonicCounterCooldown = 0;
        try {
            victim.hurtServer(h.getLevel(), h.getLevel().damageSources().mobAttack(attacker), 1.0F);
        } finally {
            DrgConfig.sonicCounterChance = chance;
            DrgConfig.sonicCounterCooldown = cooldown;
        }
        h.assertTrue(attacker.getHealth() < attacker.getMaxHealth(), "the attacker wasn't hit by the sonic counter");
        victim.discard();
        attacker.discard();
        h.succeed();
    }

    /** Awkward potion + echo shard brews Deep Vision; redstone makes it long. */
    public static void potionBrews(GameTestHelper h) {
        Holder<Potion> dv = BuiltInRegistries.POTION.get(Identifier.fromNamespaceAndPath(MOD, "deep_vision")).orElseThrow();
        Holder<Potion> ldv = BuiltInRegistries.POTION.get(Identifier.fromNamespaceAndPath(MOD, "long_deep_vision")).orElseThrow();
        PotionBrewing brewing = h.getLevel().potionBrewing();
        ItemStack out = brewing.mix(new ItemStack(Items.ECHO_SHARD), PotionContents.createItemStack(Items.POTION, Potions.AWKWARD));
        h.assertTrue(out.getOrDefault(DataComponents.POTION_CONTENTS, PotionContents.EMPTY).is(dv), "awkward + echo shard didn't make deep vision");
        ItemStack longer = brewing.mix(new ItemStack(Items.REDSTONE), out);
        h.assertTrue(longer.getOrDefault(DataComponents.POTION_CONTENTS, PotionContents.EMPTY).is(ldv), "deep vision + redstone didn't make the long one");
        h.succeed();
    }

    /** /function deeprosegold:showcase exists (it parsed, so every command in it is valid). */
    public static void showcaseLoads(GameTestHelper h) {
        h.assertTrue(h.getLevel().getServer().getFunctions().get(Identifier.fromNamespaceAndPath(MOD, "showcase")).isPresent(),
                "function deeprosegold:showcase didn't load (a command in it is invalid)");
        h.succeed();
    }
}
