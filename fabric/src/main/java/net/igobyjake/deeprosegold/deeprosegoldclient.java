package net.igobyjake.deeprosegold;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.igobyjake.deeprosegold.client.Echolocation;

// Client only: echolocation runs every client tick (see client/Echolocation).
public class deeprosegoldclient implements ClientModInitializer {
    @Override
    public void onInitializeClient() {
        ClientTickEvents.END_CLIENT_TICK.register(Echolocation::tick);
    }
}
