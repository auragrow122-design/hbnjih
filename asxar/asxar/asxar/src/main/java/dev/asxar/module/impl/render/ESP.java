package dev.asxar.module.impl.render;

import dev.asxar.module.Category;
import dev.asxar.module.Module;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.Camera;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;

public class ESP extends Module {
    private final MinecraftClient mc = MinecraftClient.getInstance();

    public ESP() {
        super("ESP", "O'yinchilarni devor orqasidan ko'rsatadi", Category.RENDER);
    }

    public void render(MatrixStack matrices, Camera camera) {
        if (!isEnabled() || mc.world == null || mc.player == null) return;

        Vec3d cam = camera.getPos();
        VertexConsumer vc = mc.getBufferBuilders().getEntityVertexConsumers()
                .getBuffer(RenderLayer.getLines());
        Matrix4f m = matrices.peek().getPositionMatrix();

        for (PlayerEntity p : mc.world.getPlayers()) {
            if (p == mc.player || p.isInvisible()) continue;
            Box box = p.getBoundingBox().offset(-cam.x, -cam.y, -cam.z);
            drawBox(m, vc, box);
        }
    }

    private void drawBox(Matrix4f m, VertexConsumer vc, Box b) {
        float r = 1f, g = 0.1f, bl = 0.1f, a = 0.9f;
        float x1 = (float) b.minX, y1 = (float) b.minY, z1 = (float) b.minZ;
        float x2 = (float) b.maxX, y2 = (float) b.maxY, z2 = (float) b.maxZ;

        line(m, vc, x1,y1,z1, x2,y1,z1, r,g,bl,a);
        line(m, vc, x2,y1,z1, x2,y1,z2, r,g,bl,a);
        line(m, vc, x2,y1,z2, x1,y1,z2, r,g,bl,a);
        line(m, vc, x1,y1,z2, x1,y1,z1, r,g,bl,a);

        line(m, vc, x1,y2,z1, x2,y2,z1, r,g,bl,a);
        line(m, vc, x2,y2,z1, x2,y2,z2, r,g,bl,a);
        line(m, vc, x2,y2,z2, x1,y2,z2, r,g,bl,a);
        line(m, vc, x1,y2,z2, x1,y2,z1, r,g,bl,a);

        line(m, vc, x1,y1,z1, x1,y2,z1, r,g,bl,a);
        line(m, vc, x2,y1,z1, x2,y2,z1, r,g,bl,a);
        line(m, vc, x2,y1,z2, x2,y2,z2, r,g,bl,a);
        line(m, vc, x1,y1,z2, x1,y2,z2, r,g,bl,a);
    }

    private void line(Matrix4f m, VertexConsumer vc,
                      float x1, float y1, float z1,
                      float x2, float y2, float z2,
                      float r, float g, float b, float a) {
        vc.vertex(m, x1, y1, z1).color(r, g, b, a).normal(0, 1, 0);
        vc.vertex(m, x2, y2, z2).color(r, g, b, a).normal(0, 1, 0);
    }
}
