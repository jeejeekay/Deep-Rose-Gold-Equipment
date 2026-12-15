package net.igobyjake.deeprosegold;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.igobyjake.deeprosegold.client.Echolocation;
import net.igobyjake.deeprosegold.client.PulloutShine;
import net.minecraft.client.renderer.item.properties.numeric.RangeSelectItemModelProperties;

// Client only: echolocation runs every client tick (see client/Echolocation).
public class deeprosegoldclient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        ClientTickEvents.END_CLIENT_TICK.register(Echolocation::tick);
        // The tools' pull-out shine (see client/PulloutShine).
        RangeSelectItemModelProperties.ID_MAPPER.put(PulloutShine.ID, PulloutShine.MAP_CODEC);
        ClientTickEvents.END_CLIENT_TICK.register(PulloutShine::tick);
    }
}
