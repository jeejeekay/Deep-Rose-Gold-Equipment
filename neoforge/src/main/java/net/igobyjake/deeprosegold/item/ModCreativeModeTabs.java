package net.igobyjake.deeprosegold.item;

import net.igobyjake.deeprosegold.deeprosegold;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.function.Supplier;

public class ModCreativeModeTabs {
    public static final DeferredRegister<CreativeModeTab> CREATIVE_MODE_TAB =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, deeprosegold.MOD_ID);

    public static final Supplier<CreativeModeTab> TAB = CREATIVE_MODE_TAB.register("deep_rose_gold_tab",
            () -> CreativeModeTab.builder().icon(() -> new ItemStack(ModItems.DEEP_ROSE_GOLD_INGOT.get()))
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

    public static void register(IEventBus eventBus) {
        CREATIVE_MODE_TAB.register(eventBus);
    }
}
