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
 * Client only: the tools' pull-out shine. After you switch to a tool (or a different item lands in your selected
 * slot) and it has finished coming up into view, this returns the frame number 0..7 for about half a second,
 * otherwise -1. "Up" = vanilla's raise has had time to run and the attack meter is full again (the hand stays
 * lowered while it recharges, so a slow axe shines later than a hoe). The tools' item model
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
    private static final int MIN_RAISE_TICKS = 6;   // vanilla lowers the old item and raises the new one over about 5 ticks
    private static final int MAX_WAIT_TICKS = 40;   // never wait longer than 2 s (e.g. very slow modded attack speeds)
    private static int waiting = -1;                // ticks since the switch while the tool is still coming up; -1 = not waiting
    private static long shineAt = Long.MIN_VALUE / 2;

    /** Every client tick: notices when the selected slot or the item in it changes, then starts the shine once the tool is up. */
    public static void tick(Minecraft mc) {
        LocalPlayer player = mc.player;
        if (player == null) { lastSlot = -1; lastItem = null; waiting = -1; return; }
        int slot = player.getInventory().getSelectedSlot();
        Item item = player.getInventory().getSelectedItem().getItem();
        if (slot != lastSlot || item != lastItem) {
            lastSlot = slot;
            lastItem = item;
            waiting = 0;
        }
        if (waiting >= 0 && ++waiting >= MIN_RAISE_TICKS
                && (player.getAttackStrengthScale(0.0F) >= 0.95F || waiting >= MAX_WAIT_TICKS)) {
            waiting = -1;
            shineAt = System.currentTimeMillis();
        }
    }

    @Override
    public float get(ItemStack stack, ClientLevel level, ItemOwner owner, int seed) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || stack != player.getInventory().getSelectedItem()) return -1;
        long t = System.currentTimeMillis() - shineAt;
        return t >= 0 && t < FRAMES * FRAME_MS ? (float) (t / FRAME_MS) : -1;
    }

    @Override
    public MapCodec<PulloutShine> type() {
        return MAP_CODEC;
    }
}
