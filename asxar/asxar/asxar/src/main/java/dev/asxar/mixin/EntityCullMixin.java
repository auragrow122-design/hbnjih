package dev.asxar.mixin;

import dev.asxar.module.impl.misc.Optimization;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.entity.EntityRenderDispatcher;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(EntityRenderDispatcher.class)
public class EntityCullMixin {
    @Inject(method = "render", at = @At("HEAD"), cancellable = true)
    private void asxar$cull(Entity entity, double x, double y, double z, float yaw,
                             float tickDelta, MatrixStack matrices,
                             VertexConsumerProvider vcp, int light, CallbackInfo ci) {
        Optimization opt = Optimization.get();
        MinecraftClient mc = MinecraftClient.getInstance();
        if (opt == null || !opt.isEntityCulling() || mc.player == null) return;
        if (entity == mc.player) return;
        double d = opt.getCullDistance();
        if (entity.squaredDistanceTo(mc.player) > d * d) ci.cancel();
    }
}
