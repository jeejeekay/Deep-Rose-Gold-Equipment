package net.igobyjake.deeprosegold.client;

import com.mojang.serialization.MapCodec;
import net.igobyjake.deeprosegold.deeprosegold;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.item.properties.numeric.RangeSelectItemModelProperty;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.ItemOwner;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/**
 * Client only: the tools' pull-out shine. Right after you switch to a tool (or a different item lands in your
 * selected slot) this returns the frame number 0..7 for about half a second, otherwise -1. The tools' item model
 * definitions (items/*.json) "range_dispatch" on this property (deeprosegold:pullout) to show <tool>_pullout_<frame>,
 * made by pullout.py; -1 falls back to the normal model. Only your own selected tool plays it (hand and hotbar).
 */
public record PulloutShine() implements RangeSelectItemModelProperty {
    public static final Identifier ID = Identifier.fromNamespaceAndPath(deeprosegold.MOD_ID, "pullout");
    public static final MapCodec<PulloutShine> MAP_CODEC = MapCodec.unit(new PulloutShine());
    private static final int FRAMES = 8;
    private static final long FRAME_MS = 60;

    private static int lastSlot = -1;
    private static Item lastItem;
    private static long switchedAt = Long.MIN_VALUE / 2;

    /** Every client tick: notices when the selected slot or the item in it changes. */
    public static void tick(Minecraft mc) {
        LocalPlayer player = mc.player;
        if (player == null) { lastSlot = -1; lastItem = null; return; }
        int slot = player.getInventory().getSelectedSlot();
        Item item = player.getInventory().getSelectedItem().getItem();
        if (slot != lastSlot || item != lastItem) {
            lastSlot = slot;
            lastItem = item;
            switchedAt = System.currentTimeMillis();
        }
    }

    @Override
    public float get(ItemStack stack, ClientLevel level, ItemOwner owner, int seed) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || stack != player.getInventory().getSelectedItem()) return -1;
        long t = System.currentTimeMillis() - switchedAt;
        return t >= 0 && t < FRAMES * FRAME_MS ? (float) (t / FRAME_MS) : -1;
    }

    @Override
    public MapCodec<PulloutShine> type() {
        return MAP_CODEC;
    }
}
