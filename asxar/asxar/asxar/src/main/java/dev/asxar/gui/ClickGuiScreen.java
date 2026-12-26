package dev.asxar.gui;

import dev.asxar.module.Category;
import dev.asxar.module.Module;
import dev.asxar.module.ModuleManager;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.text.Text;

import java.util.List;

public class ClickGuiScreen extends Screen {
    public ClickGuiScreen() {
        super(Text.literal("ASXAR"));
    }

    @Override
    public void render(DrawContext ctx, int mouseX, int mouseY, float delta) {
        ctx.fill(0, 0, this.width, this.height, 0x90000000);

        int panelW = 180, panelH = 240, gap = 14;
        int cats = Category.values().length;
        int startX = (this.width - (cats * panelW + (cats - 1) * gap)) / 2;
        int startY = (this.height - panelH) / 2;

        int i = 0;
        for (Category cat : Category.values()) {
            int x = startX + i * (panelW + gap);
            ctx.fill(x, startY, x + panelW, startY + panelH, 0xFF16161C);
            ctx.fill(x, startY, x + panelW, startY + 26, 0xFFE01020);
            ctx.drawTextWithShadow(this.textRenderer, cat.label, x + 8, startY + 8, 0xFFFFFFFF);

            List<Module> mods = ModuleManager.byCategory(cat);
            int my = startY + 32;
            for (Module m : mods) {
                ctx.drawTextWithShadow(this.textRenderer,
                        (m.isEnabled() ? "[+] " : "[-] ") + m.getName(),
                        x + 10, my, m.isEnabled() ? 0xFFE01020 : 0xFFFFFFFF);
                my += 18;
            }
            i++;
        }
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        int panelW = 180, panelH = 240, gap = 14;
        int cats = Category.values().length;
        int startX = (this.width - (cats * panelW + (cats - 1) * gap)) / 2;
        int startY = (this.height - panelH) / 2;

        int i = 0;
        for (Category cat : Category.values()) {
            int x = startX + i * (panelW + gap);
            List<Module> mods = ModuleManager.byCategory(cat);
            int my = startY + 32;
            for (Module m : mods) {
                if (mouseX >= x + 8 && mouseX <= x + panelW - 8 && mouseY >= my && mouseY <= my + 16) {
                    m.toggle();
                    return true;
                }
                my += 18;
            }
            i++;
        }
        return super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean shouldPause() { return false; }
}
