package net.igobyjake.deeprosegold.gametest;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * Registers each check in DrgChecks as a GameTest function. Each one also has a
 * data/deeprosegold/test_instance/<name>.json saying how to run it.
 * Run them all with: gradlew runGameTestServer
 */
@EventBusSubscriber(modid = "deeprosegold")
public final class DrgGameTests {
    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.TEST_FUNCTION, helper -> {
            helper.register(id("set_bonus"), DrgChecks::setBonus);
            helper.register(id("sonic_counter"), DrgChecks::sonicCounter);
            helper.register(id("deep_vision_brews"), DrgChecks::deepVisionBrews);
            helper.register(id("showcase_loads"), DrgChecks::showcaseLoads);
        });
    }

    private static Identifier id(String name) {
        return Identifier.fromNamespaceAndPath("deeprosegold", name);
    }
}
