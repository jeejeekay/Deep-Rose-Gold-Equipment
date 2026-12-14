package net.igobyjake.deeprosegold.item;

import net.igobyjake.deeprosegold.deeprosegold;
import net.igobyjake.deeprosegold.util.ModTags;
import net.minecraft.util.Util;
import net.minecraft.core.Registry;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.equipment.ArmorMaterial;
import net.minecraft.world.item.equipment.ArmorType;
import net.minecraft.world.item.equipment.EquipmentAsset;

import java.util.EnumMap;

public class ModArmorMaterials {
    public static final ResourceKey<? extends Registry<EquipmentAsset>> ROOT_ID = ResourceKey.createRegistryKey(Identifier.withDefaultNamespace("equipment_asset"));
    // -> assets/deeprosegold/equipment/deep_rose_gold.json (what the worn armor looks like)
    public static final ResourceKey<EquipmentAsset> DEEP_ROSE_GOLD = ResourceKey.create(ROOT_ID, Identifier.fromNamespaceAndPath(deeprosegold.MOD_ID, "deep_rose_gold"));

    // Diamond's numbers (33 durability multiplier, 3/6/8/3 armor, 2 toughness), rose gold's enchantability (45).
    public static final ArmorMaterial DEEP_ROSE_GOLD_ARMOR_MATERIAL = new ArmorMaterial(33,
            Util.make(new EnumMap<>(ArmorType.class), attribute -> {
                attribute.put(ArmorType.BOOTS, 3);
                attribute.put(ArmorType.LEGGINGS, 6);
                attribute.put(ArmorType.CHESTPLATE, 8);
                attribute.put(ArmorType.HELMET, 3);
                attribute.put(ArmorType.BODY, 11);
            }), 45, SoundEvents.ARMOR_EQUIP_DIAMOND,
            2.0F, 0.0F, ModTags.Items.REPAIRABLE, DEEP_ROSE_GOLD);
}
