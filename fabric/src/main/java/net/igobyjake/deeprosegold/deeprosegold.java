package net.igobyjake.deeprosegold;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.loot.v3.LootTableEvents;
import net.igobyjake.deeprosegold.config.ConfigFile;
import net.igobyjake.deeprosegold.effect.SonicCounter;
import net.fabricmc.fabric.api.registry.FabricBrewingRecipeRegistryBuilder;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.Potions;
import net.igobyjake.deeprosegold.effect.ModEffects;
import net.igobyjake.deeprosegold.effect.SetBonus;
import net.igobyjake.deeprosegold.item.ModItemGroups;
import net.igobyjake.deeprosegold.item.ModItems;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.storage.loot.LootPool;
import net.minecraft.world.level.storage.loot.LootTable;
import net.minecraft.world.level.storage.loot.entries.EmptyLootItem;
import net.minecraft.world.level.storage.loot.entries.LootItem;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

// Deep Rose Gold Equipment: a sister mod of Rose Gold Equipment (which must be installed too).
public class deeprosegold implements ModInitializer {
    public static final String MOD_ID = "deeprosegold";
    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);
    private static final ResourceKey<LootTable> CHESTS_ANCIENT_CITY =
            ResourceKey.create(Registries.LOOT_TABLE, Identifier.withDefaultNamespace("chests/ancient_city"));
    private static final ResourceKey<LootTable> ENTITIES_WARDEN =
            ResourceKey.create(Registries.LOOT_TABLE, Identifier.withDefaultNamespace("entities/warden"));

    @Override
    public void onInitialize() {
        ConfigFile.load();   // settings (config/deeprosegold.json)
        ModItems.registerModItems();
        ModEffects.registerModEffects();
        ModItemGroups.registerItemGroups();

        // Sonic counter after a hit lands (shared code in effect/SonicCounter).
        ServerLivingEntityEvents.AFTER_DAMAGE.register((entity, source, baseDamage, damageTaken, blocked) -> {
            if (!blocked) SonicCounter.afterHurt(entity, source);
        });

        // Potion of Deep Vision (splash and lingering versions come from the usual gunpowder / dragon's breath).
        FabricBrewingRecipeRegistryBuilder.BUILD.register(builder -> {
            builder.addMix(Potions.AWKWARD, Items.ECHO_SHARD, ModEffects.DEEP_VISION_POTION);
            builder.addMix(ModEffects.DEEP_VISION_POTION, Items.REDSTONE, ModEffects.LONG_DEEP_VISION_POTION);
        });

        // "Deep Rosey" effect while the full set is worn (checked twice a second).
        ServerTickEvents.END_SERVER_TICK.register(server -> {
            if (server.getTickCount() % SetBonus.CHECK_TICKS == 0) {
                server.getPlayerList().getPlayers().forEach(SetBonus::update);
            }
        });

        // Where the smithing template is found. Adds a pool to those loot tables as they load instead of
        // replacing the files, so other mods' changes to them still work.
        LootTableEvents.MODIFY.register((key, tableBuilder, source, registries) -> {
            if (key.equals(CHESTS_ANCIENT_CITY)) tableBuilder.withPool(LootPool.lootPool().add(LootItem.lootTableItem(ModItems.DEEP_ROSE_SMITHING_TEMPLATE).setWeight(20)).add(EmptyLootItem.emptyItem().setWeight(80)));   // 20%
            if (key.equals(ENTITIES_WARDEN)) tableBuilder.withPool(LootPool.lootPool().add(LootItem.lootTableItem(ModItems.DEEP_ROSE_SMITHING_TEMPLATE).setWeight(100)));   // 100%
        });
    }
}
