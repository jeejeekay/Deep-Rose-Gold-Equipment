package net.igobyjake.deeprosegold.gametest;

import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;

// Fabric runs every @GameTest method listed through the "fabric-gametest" entrypoint
// (src/gametest/resources/fabric.mod.json). The checks themselves are in DrgChecks.
public class DrgGameTests {
    // An empty 13x9x13 room (src/gametest/resources/data/deeprosegold/structure/arena.nbt).
    private static final String ARENA = "deeprosegold:arena";

    @GameTest(structure = ARENA, maxTicks = 100)
    public void setBonus(GameTestHelper helper) { DrgChecks.setBonus(helper); }

    @GameTest(structure = ARENA, maxTicks = 100)
    public void sonicCounter(GameTestHelper helper) { DrgChecks.sonicCounter(helper); }

    @GameTest(structure = ARENA, maxTicks = 100)
    public void deepVisionBrews(GameTestHelper helper) { DrgChecks.deepVisionBrews(helper); }

    @GameTest
    public void showcaseLoads(GameTestHelper helper) { DrgChecks.showcaseLoads(helper); }
}
