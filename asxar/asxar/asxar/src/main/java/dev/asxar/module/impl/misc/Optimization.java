package dev.asxar.module.impl.misc;

import dev.asxar.module.Category;
import dev.asxar.module.Module;

public class Optimization extends Module {
    private static volatile Optimization instance;

    public Optimization() {
        super("Optimization", "FPS boost va entity culling", Category.MISC);
        instance = this;
    }

    public static Optimization get() { return instance; }
    public boolean isEntityCulling() { return isEnabled(); }
    public double getCullDistance() { return 48.0; }
}
