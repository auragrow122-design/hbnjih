package dev.asxar.module.impl.render;

import dev.asxar.module.Category;
import dev.asxar.module.Module;

public class Visuals extends Module {
    private static float skyR = 0.05f, skyG = 0.02f, skyB = 0.12f;

    public Visuals() {
        super("Visuals", "Osmon rangi va HUD", Category.VISUALS);
    }

    public boolean isCustomSky() { return isEnabled(); }
    public float getSkyR() { return skyR; }
    public float getSkyG() { return skyG; }
    public float getSkyB() { return skyB; }
    public boolean isHudWatermark() { return isEnabled(); }
}
