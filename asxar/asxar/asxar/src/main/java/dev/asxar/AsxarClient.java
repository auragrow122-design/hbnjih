package dev.asxar;

import dev.asxar.auth.AuthManager;
import dev.asxar.gui.AdminPanelScreen;
import dev.asxar.gui.ClickGuiScreen;
import dev.asxar.gui.LoginScreen;
import dev.asxar.module.ModuleManager;
import dev.asxar.module.impl.render.ESP;
import dev.asxar.module.impl.render.Visuals;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderEvents;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.util.InputUtil;
import net.minecraft.text.Text;
import org.lwjgl.glfw.GLFW;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class AsxarClient implements ClientModInitializer {
    public static final Logger LOGGER = LoggerFactory.getLogger("ASXAR");
    private static KeyBinding guiKey;
    private static KeyBinding adminKey;

    @Override
    public void onInitializeClient() {
        ModuleManager.init();

        guiKey = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.asxar.gui", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_RIGHT_SHIFT, "ASXAR"));
        adminKey = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.asxar.admin", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_F8, "ASXAR"));

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            if (!AuthManager.isAuthenticated() || AuthManager.isKilled()) return;
            while (guiKey.wasPressed()) client.setScreen(new ClickGuiScreen());
            while (adminKey.wasPressed() && AuthManager.isAdmin())
                client.setScreen(new AdminPanelScreen());
            ModuleManager.tickAll();
        });

        WorldRenderEvents.AFTER_ENTITIES.register(ctx -> {
            if (!AuthManager.isAuthenticated() || AuthManager.isKilled()) return;
            ESP esp = (ESP) ModuleManager.byName("ESP");
            if (esp != null) esp.render(ctx.matrixStack(), ctx.camera());
        });

        HudRenderCallback.EVENT.register((drawContext, tickCounter) -> {
            if (!AuthManager.isAuthenticated() || AuthManager.isKilled()) return;
            Visuals v = (Visuals) ModuleManager.byName("Visuals");
            if (v != null && v.isHudWatermark()) {
                drawContext.drawTextWithShadow(MinecraftClient.getInstance().textRenderer,
                        "ASXAR", 6, 6, 0xFFE01020);
            }
        });

        MinecraftClient.getInstance().send(() -> {
            if (!AuthManager.isAuthenticated())
                MinecraftClient.getInstance().setScreen(new LoginScreen());
        });
    }

    public static void onKilled() {
        MinecraftClient.getInstance().send(() -> {
            MinecraftClient c = MinecraftClient.getInstance();
            if (c.player != null)
                c.player.sendMessage(Text.literal("§c[ASXAR] Litsenziya bekor qilindi."), false);
            c.setScreen(null);
        });
    }
}
