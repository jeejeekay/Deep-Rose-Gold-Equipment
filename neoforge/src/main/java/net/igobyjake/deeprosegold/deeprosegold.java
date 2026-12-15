package net.igobyjake.deeprosegold;

import com.mojang.logging.LogUtils;
import net.igobyjake.deeprosegold.config.ModConfigs;
import net.igobyjake.deeprosegold.effect.ModEffects;
import net.igobyjake.deeprosegold.effect.SetBonus;
import net.igobyjake.deeprosegold.effect.SonicCounter;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.Potions;
import net.neoforged.neoforge.event.brewing.RegisterBrewingRecipesEvent;
import net.igobyjake.deeprosegold.item.ModCreativeModeTabs;
import net.igobyjake.deeprosegold.item.ModItems;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import org.slf4j.Logger;

// Deep Rose Gold Equipment: a sister mod of Rose Gold Equipment (which must be installed too).
// The value here should match an entry in the META-INF/neoforge.mods.toml file
@Mod(deeprosegold.MOD_ID)
public class deeprosegold {
    public static final String MOD_ID = "deeprosegold";
    public static final Logger LOGGER = LogUtils.getLogger();

    public deeprosegold(IEventBus modEventBus, ModContainer modContainer) {
        ModConfigs.register(modEventBus, modContainer);   // settings (config/deeprosegold-common.toml)
        ModItems.register(modEventBus);
        ModEffects.register(modEventBus);
        ModCreativeModeTabs.register(modEventBus);

        NeoForge.EVENT_BUS.addListener(deeprosegold::afterDamage);
        NeoForge.EVENT_BUS.addListener(deeprosegold::brewing);
        NeoForge.EVENT_BUS.addListener(deeprosegold::playerTick);
    }

    // "Deep Rosey" effect while the full set is worn (checked twice a second).
    private static void playerTick(PlayerTickEvent.Post event) {
        if (!event.getEntity().level().isClientSide() && event.getEntity().tickCount % SetBonus.CHECK_TICKS == 0) {
            SetBonus.update(event.getEntity());
        }
    }

    // Potion of Deep Vision (splash and lingering versions come from the usual gunpowder / dragon's breath).
    private static void brewing(RegisterBrewingRecipesEvent event) {
        event.getBuilder().addMix(Potions.AWKWARD, Items.ECHO_SHARD, ModEffects.DEEP_VISION_POTION);
        event.getBuilder().addMix(ModEffects.DEEP_VISION_POTION, Items.REDSTONE, ModEffects.LONG_DEEP_VISION_POTION);
    }

    // Sonic counter: after the hit landed (not when a shield blocked all of it).
    private static void afterDamage(LivingDamageEvent.Post event) {
        if (event.getOriginalDamage() > event.getBlockedDamage()) {
            SonicCounter.afterHurt(event.getEntity(), event.getSource());
        }
    }
}
