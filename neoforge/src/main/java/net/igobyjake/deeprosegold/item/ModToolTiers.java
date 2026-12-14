package net.igobyjake.deeprosegold.item;

import net.igobyjake.deeprosegold.util.ModTags;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.item.ToolMaterial;

public class ModToolTiers {
    // Diamond mining level, durability (1561) and damage (+3); rose gold's mining speed (10) and enchantability (45).
    public static final ToolMaterial DEEP_ROSE_GOLD = new ToolMaterial(BlockTags.INCORRECT_FOR_DIAMOND_TOOL,
            1561, 10.0F, 3.0F, 45, ModTags.Items.REPAIRABLE);
}
