package dev.asxar.gui;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.Text;

public class AdminPanelScreen extends Screen {
    public AdminPanelScreen() {
        super(Text.literal("ASXAR — Admin Panel"));
    }

    @Override
    public void render(DrawContext ctx, int mouseX, int mouseY, float delta) {
        ctx.fill(0, 0, this.width, this.height, 0xE0000000);
        ctx.drawCenteredTextWithShadow(this.textRenderer, "ASXAR ADMIN PANEL",
                this.width / 2, 40, 0xFFE01020);
    }

    @Override
    public boolean shouldPause() { return false; }
}
