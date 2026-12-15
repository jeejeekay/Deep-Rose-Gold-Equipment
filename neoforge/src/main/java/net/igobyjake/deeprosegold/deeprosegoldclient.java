package net.igobyjake.deeprosegold;

import net.igobyjake.deeprosegold.client.Echolocation;
import net.minecraft.client.Minecraft;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.gui.ConfigurationScreen;
import net.neoforged.neoforge.client.gui.IConfigScreenFactory;
import net.igobyjake.deeprosegold.client.ArmorShine;
import net.igobyjake.deeprosegold.client.PulloutShine;
import net.igobyjake.deeprosegold.item.ModItems;
import net.neoforged.neoforge.client.event.RegisterRangeSelectItemModelPropertyEvent;
import net.minecraft.client.resources.model.EquipmentClientInfo;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;

// Client only: the "Config" button in the Mods list opens NeoForge's built-in settings screen
// (config/ModConfigs + lang deeprosegold.configuration.*).
@Mod(value = deeprosegold.MOD_ID, dist = Dist.CLIENT)
@EventBusSubscriber(modid = deeprosegold.MOD_ID, value = Dist.CLIENT)
public class deeprosegoldclient {
    public deeprosegoldclient(ModContainer container) {
        container.registerExtensionPoint(IConfigScreenFactory.class, ConfigurationScreen::new);
    }

    // Echolocation runs on the client every tick (see client/Echolocation).
    @SubscribeEvent
    public static void clientTick(ClientTickEvent.Post event) {
        Echolocation.tick(Minecraft.getInstance());
        PulloutShine.tick(Minecraft.getInstance());
    }

    // The tools' pull-out shine (see client/PulloutShine): the item model property, and its tick below.
    @SubscribeEvent
    public static void pulloutProperty(RegisterRangeSelectItemModelPropertyEvent event) {
        event.register(PulloutShine.ID, PulloutShine.MAP_CODEC);
    }

    // The worn armor's shine wave (see client/ArmorShine).
    @SubscribeEvent
    public static void armorShine(RegisterClientExtensionsEvent event) {
        event.registerItem(new IClientItemExtensions() {
            @Override
            public Identifier getArmorTexture(ItemStack stack, EquipmentClientInfo.LayerType type, EquipmentClientInfo.Layer layer, Identifier _default) {
                return ArmorShine.texture(_default);
            }
        }, ModItems.DEEP_ROSE_GOLDEN_HELMET.get(), ModItems.DEEP_ROSE_GOLDEN_CHESTPLATE.get(),
           ModItems.DEEP_ROSE_GOLDEN_LEGGINGS.get(), ModItems.DEEP_ROSE_GOLDEN_BOOTS.get());
    }
}
