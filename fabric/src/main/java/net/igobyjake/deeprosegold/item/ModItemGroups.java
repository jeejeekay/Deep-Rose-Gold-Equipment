package net.igobyjake.deeprosegold.item;

import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.igobyjake.deeprosegold.deeprosegold;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;

public class ModItemGroups {
    public static final CreativeModeTab GROUP = Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB,
            Identifier.fromNamespaceAndPath(deeprosegold.MOD_ID, "deep_rose_gold_group"),
            FabricCreativeModeTab.builder().icon(() -> new ItemStack(ModItems.DEEP_ROSE_GOLD_INGOT))
                    .title(Component.translatable("itemgroup.deeprosegold.deep_rose_gold_group"))
                    .displayItems((parameters, output) -> {
                        output.accept(ModItems.DEEP_ROSE_GOLD_INGOT);
                        output.accept(ModItems.DEEP_ROSE_SMITHING_TEMPLATE);
                        output.accept(ModItems.DEEP_ROSE_GOLDEN_SWORD);
                        output.accept(ModItems.DEEP_ROSE_GOLDEN_SPEAR);
                        output.accept(ModItems.DEEP_ROSE_GOLDEN_PICKAXE);
                        output.accept(ModItems.DEEP_ROSE_GOLDEN_SHOVEL);
                        output.accept(ModItems.DEEP_ROSE_GOLDEN_AXE);
                        output.accept(ModItems.DEEP_ROSE_GOLDEN_HOE);
                        output.accept(ModItems.DEEP_ROSE_GOLDEN_HELMET);
                        output.accept(ModItems.DEEP_ROSE_GOLDEN_CHESTPLATE);
                        output.accept(ModItems.DEEP_ROSE_GOLDEN_LEGGINGS);
                        output.accept(ModItems.DEEP_ROSE_GOLDEN_BOOTS);
                        output.accept(ModItems.DEEP_ROSE_GOLDEN_HORSE_ARMOR);
                        output.accept(ModItems.DEEP_ROSE_GOLDEN_NAUTILUS_ARMOR);
                    }).build());

    public static void registerItemGroups() {
        deeprosegold.LOGGER.info("Registering item groups for " + deeprosegold.MOD_ID);
    }
}
