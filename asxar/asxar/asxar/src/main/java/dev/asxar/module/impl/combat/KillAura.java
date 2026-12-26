package dev.asxar.module.impl.combat;

import dev.asxar.module.Category;
import dev.asxar.module.Module;
import net.minecraft.client.MinecraftClient;
import net.minecraft.command.argument.EntityAnchorArgumentType;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.util.Hand;

public class KillAura extends Module {
    private final MinecraftClient mc = MinecraftClient.getInstance();
    private long lastAttack = 0L;

    public KillAura() {
        super("KillAura", "Atrofdagi o'yinchilarga avtomatik zarba", Category.COMBAT);
    }

    @Override
    public void onTick() {
        if (mc.player == null || mc.world == null) return;
        if (mc.player.getAttackCooldownProgress(0f) < 0.9f) return;
        if (System.currentTimeMillis() - lastAttack < 100) return;

        for (PlayerEntity p : mc.world.getPlayers()) {
            if (p == mc.player || p.isDead()) continue;
            if (mc.player.distanceTo(p) > 4.2) continue;

            mc.player.lookAt(EntityAnchorArgumentType.EntityAnchor.EYES,
                    p.getPos().add(0, p.getHeight() * 0.5, 0));
            mc.interactionManager.attackEntity(mc.player, p);
            mc.player.swingHand(Hand.MAIN_HAND);
            lastAttack = System.currentTimeMillis();
            return;
        }
    }
}
