package net.igobyjake.deeprosegold.util;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.Item;

// Vanilla-only (same file on Fabric and NeoForge).
public class ModTags {
    private static final String MOD_ID = "deeprosegold";

    public static class Items {
        /** What repairs deep rose gold equipment gear in an anvil. */
        public static final TagKey<Item> REPAIRABLE = TagKey.create(Registries.ITEM, id("deep_rose_gold_repairable"));
        /** The four armor pieces; wearing all of them turns on the set bonus. */
        public static final TagKey<Item> ARMOR = TagKey.create(Registries.ITEM, id("deep_rose_gold_armor"));
        /** Horse and nautilus armor: one piece gives the mount, and whoever rides it, the set bonus. */
        public static final TagKey<Item> MOUNT_ARMOR = TagKey.create(Registries.ITEM, id("deep_rose_gold_mount_armor"));
    }

    private static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(MOD_ID, path);
    }
}
