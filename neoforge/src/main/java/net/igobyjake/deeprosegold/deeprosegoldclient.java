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
    }
}
