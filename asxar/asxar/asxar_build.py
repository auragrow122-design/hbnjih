# language: Python 3, file: asxar_build.py
from pathlib import Path

ROOT = Path("asxar")
FILES = {}

def add(path, content):
    FILES[path] = content

add("gradle.properties", """org.gradle.jvmargs=-Xmx2G
minecraft_version=1.21.1
yarn_mappings=1.21.1+build.3
loader_version=0.16.9
fabric_version=0.115.4+1.21.1
mod_version=1.0.0
maven_group=dev.asxar
archives_base_name=asxar
""")

add("settings.gradle", """pluginManagement {
    repositories {
        maven { name = 'Fabric'; url = 'https://maven.fabricmc.net/' }
        mavenCentral()
        gradlePluginPortal()
    }
}
rootProject.name = "asxar"
""")

add("build.gradle", """plugins {
    id 'fabric-loom' version '1.7-SNAPSHOT'
    id 'java'
}

version = project.mod_version
group = project.maven_group
base { archivesName = project.archives_base_name }

repositories { mavenCentral() }

dependencies {
    minecraft "com.mojang:minecraft:${project.minecraft_version}"
    mappings "net.fabricmc:yarn:${project.yarn_mappings}:v2"
    modImplementation "net.fabricmc:fabric-loader:${project.loader_version}"
    modImplementation "net.fabricmc.fabric-api:fabric-api:${project.fabric_version}"
}

processResources {
    inputs.property "version", project.version
    filesMatching("fabric.mod.json") { expand "version": project.version }
}

tasks.withType(JavaCompile).configureEach { it.options.release = 21 }

java {
    sourceCompatibility = JavaVersion.VERSION_21
    targetCompatibility = JavaVersion.VERSION_21
}
""")

add("src/main/resources/fabric.mod.json", """{
  "schemaVersion": 1,
  "id": "asxar",
  "version": "${version}",
  "name": "ASXAR",
  "description": "ASXAR client",
  "authors": ["ASXAR"],
  "license": "All-Rights-Reserved",
  "environment": "client",
  "entrypoints": { "client": ["dev.asxar.AsxarClient"] },
  "mixins": [ "asxar.mixins.json" ],
  "depends": {
    "fabricloader": ">=0.16.9",
    "minecraft": "~1.21.1",
    "java": ">=21",
    "fabric-api": "*"
  }
}
""")

add("src/main/resources/asxar.mixins.json", """{
  "required": true,
  "minVersion": "0.8",
  "package": "dev.asxar.mixin",
  "compatibilityLevel": "JAVA_21",
  "client": [ "SkyColorMixin", "EntityCullMixin" ],
  "injectors": { "defaultRequire": 1 }
}
""")

add(".github/workflows/build.yml", """name: Build ASXAR

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Fayl tekshiruvi
        run: |
          test -f build.gradle || (echo "build.gradle yo'q" && exit 1)
          test -f src/main/java/dev/asxar/AsxarClient.java || (echo "AsxarClient.java yo'q" && exit 1)
          echo "Hammasi joyida"

      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '21'

      - uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.12'

      - run: gradle build --stacktrace

      - run: ls -lah build/libs/

      - uses: actions/upload-artifact@v4
        with:
          name: asxar-jar
          path: build/libs/*.jar
          if-no-files-found: error
          retention-days: 30
""")

add("src/main/java/dev/asxar/AsxarClient.java", """package dev.asxar;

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
""")

add("src/main/java/dev/asxar/module/Category.java", """package dev.asxar.module;

public enum Category {
    COMBAT("Combat"), RENDER("Render"), VISUALS("Visuals"), MISC("Misc");
    public final String label;
    Category(String label) { this.label = label; }
}
""")

add("src/main/java/dev/asxar/module/Module.java", """package dev.asxar.module;

public abstract class Module {
    private final String name;
    private final String description;
    private final Category category;
    private boolean enabled;

    protected Module(String name, String description, Category category) {
        this.name = name;
        this.description = description;
        this.category = category;
    }

    public String getName() { return name; }
    public String getDescription() { return description; }
    public Category getCategory() { return category; }
    public boolean isEnabled() { return enabled; }
    public void toggle() { enabled = !enabled; }
    public void setEnabled(boolean value) { this.enabled = value; }
    public void onTick() {}
}
""")

add("src/main/java/dev/asxar/module/ModuleManager.java", """package dev.asxar.module;

import dev.asxar.module.impl.combat.KillAura;
import dev.asxar.module.impl.combat.TriggerBot;
import dev.asxar.module.impl.misc.Optimization;
import dev.asxar.module.impl.render.ESP;
import dev.asxar.module.impl.render.Visuals;

import java.util.ArrayList;
import java.util.List;

public final class ModuleManager {
    private static final List<Module> MODULES = new ArrayList<>();

    public static void init() {
        MODULES.add(new KillAura());
        MODULES.add(new TriggerBot());
        MODULES.add(new ESP());
        MODULES.add(new Visuals());
        MODULES.add(new Optimization());
    }

    public static List<Module> getAll() { return MODULES; }

    public static List<Module> byCategory(Category c) {
        return MODULES.stream().filter(m -> m.getCategory() == c).toList();
    }

    public static Module byName(String name) {
        return MODULES.stream()
                .filter(m -> m.getName().equalsIgnoreCase(name))
                .findFirst().orElse(null);
    }

    public static void tickAll() {
        for (Module m : MODULES) if (m.isEnabled()) m.onTick();
    }

    public static void panic() {
        for (Module m : MODULES) m.setEnabled(false);
    }
}
""")

add("src/main/java/dev/asxar/auth/LicenseType.java", """package dev.asxar.auth;

public enum LicenseType {
    DAY_1("1 kunlik", 1),
    MONTH_1("1 oylik", 30),
    PREMIUM_3M("Premium 3 oy", 90),
    ADMIN("Admin", 36500);

    public final String label;
    public final int days;

    LicenseType(String label, int days) {
        this.label = label;
        this.days = days;
    }

    public static LicenseType fromString(String s) {
        return switch (s == null ? "" : s.toLowerCase()) {
            case "month_1" -> MONTH_1;
            case "premium_3m" -> PREMIUM_3M;
            case "admin" -> ADMIN;
            default -> DAY_1;
        };
    }
}
""")

add("src/main/java/dev/asxar/auth/HwidUtil.java", """package dev.asxar.auth;

import java.net.NetworkInterface;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Collections;

public final class HwidUtil {
    private HwidUtil() {}

    public static String getHwid() {
        try {
            StringBuilder sb = new StringBuilder();
            sb.append(System.getProperty("os.name", "")).append('|')
              .append(System.getProperty("user.name", ""));
            for (NetworkInterface ni : Collections.list(NetworkInterface.getNetworkInterfaces())) {
                if (ni.isLoopback() || !ni.isUp()) continue;
                byte[] mac = ni.getHardwareAddress();
                if (mac == null) continue;
                for (byte b : mac) sb.append(String.format("%02X", b));
                break;
            }
            byte[] hash = MessageDigest.getInstance("SHA-256")
                    .digest(sb.toString().getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder();
            for (byte b : hash) hex.append(String.format("%02x", b));
            return hex.substring(0, 32);
        } catch (Exception e) {
            return "hwid-fallback";
        }
    }
}
""")

add("src/main/java/dev/asxar/auth/AuthManager.java", """package dev.asxar.auth;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import dev.asxar.AsxarClient;
import dev.asxar.module.ModuleManager;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

public final class AuthManager {
    public static final String BASE = "https://your-asxar-server.example.com";
    private static final String ADMIN_SECRET = "12345678900987654321";

    private static final Gson GSON = new Gson();
    private static final HttpClient HTTP = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(8)).build();

    private static String token;
    private static LicenseType license;
    private static boolean admin;
    private static volatile boolean authenticated;
    private static volatile boolean killed;
    private static Thread heartbeatThread;

    private AuthManager() {}

    public static boolean isAuthenticated() { return authenticated; }
    public static boolean isAdmin() { return admin; }
    public static LicenseType getLicense() { return license; }
    public static boolean isKilled() { return killed; }

    public static boolean login(String gmail, String password) {
        if (ADMIN_SECRET.equals(gmail) && ADMIN_SECRET.equals(password)) {
            admin = true;
            authenticated = true;
            license = LicenseType.ADMIN;
            token = "admin-local";
            return true;
        }
        try {
            JsonObject body = new JsonObject();
            body.addProperty("gmail", gmail);
            body.addProperty("password", password);
            body.addProperty("hwid", HwidUtil.getHwid());

            HttpRequest req = HttpRequest.newBuilder()
                    .uri(URI.create(BASE + "/auth/login"))
                    .timeout(Duration.ofSeconds(10))
                    .header("Content-Type", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(GSON.toJson(body)))
                    .build();

            HttpResponse<String> res = HTTP.send(req, HttpResponse.BodyHandlers.ofString());
            if (res.statusCode() != 200) return false;

            JsonObject json = GSON.fromJson(res.body(), JsonObject.class);
            if (!json.has("valid") || !json.get("valid").getAsBoolean()) return false;

            token = json.get("token").getAsString();
            license = LicenseType.fromString(json.get("license").getAsString());
            authenticated = true;
            startHeartbeat();
            return true;
        } catch (Exception e) {
            AsxarClient.LOGGER.error("ASXAR login xatosi", e);
            return false;
        }
    }

    private static void startHeartbeat() {
        if (heartbeatThread != null && heartbeatThread.isAlive()) return;
        heartbeatThread = new Thread(() -> {
            while (authenticated && !killed) {
                try {
                    Thread.sleep(30_000);
                    JsonObject body = new JsonObject();
                    body.addProperty("token", token);
                    body.addProperty("hwid", HwidUtil.getHwid());

                    HttpRequest req = HttpRequest.newBuilder()
                            .uri(URI.create(BASE + "/heartbeat"))
                            .timeout(Duration.ofSeconds(8))
                            .header("Content-Type", "application/json")
                            .POST(HttpRequest.BodyPublishers.ofString(GSON.toJson(body)))
                            .build();

                    HttpResponse<String> res = HTTP.send(req, HttpResponse.BodyHandlers.ofString());
                    JsonObject json = GSON.fromJson(res.body(), JsonObject.class);
                    boolean active = json.has("active") && json.get("active").getAsBoolean();

                    if (!active) {
                        killed = true;
                        authenticated = false;
                        ModuleManager.panic();
                        AsxarClient.onKilled();
                        break;
                    }
                } catch (InterruptedException ie) {
                    Thread.currentThread().interrupt();
                    break;
                } catch (Exception ignored) {}
            }
        }, "asxar-heartbeat");
        heartbeatThread.setDaemon(true);
        heartbeatThread.start();
    }

    public static void logout() {
        authenticated = false;
        token = null;
        license = null;
        admin = false;
        killed = false;
        ModuleManager.panic();
    }
}
""")

add("src/main/java/dev/asxar/module/impl/combat/KillAura.java", """package dev.asxar.module.impl.combat;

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
""")

add("src/main/java/dev/asxar/module/impl/combat/TriggerBot.java", """package dev.asxar.module.impl.combat;

import dev.asxar.module.Category;
import dev.asxar.module.Module;
import net.minecraft.client.MinecraftClient;
import net.minecraft.entity.Entity;
import net.minecraft.util.Hand;
import net.minecraft.util.hit.EntityHitResult;

public class TriggerBot extends Module {
    private final MinecraftClient mc = MinecraftClient.getInstance();
    private long lastAttack = 0L;

    public TriggerBot() {
        super("TriggerBot", "Krossxair nishonda bo'lsa avtomatik uradi", Category.COMBAT);
    }

    @Override
    public void onTick() {
        if (mc.player == null || mc.world == null) return;
        if (mc.player.getAttackCooldownProgress(0f) < 0.9f) return;
        if (System.currentTimeMillis() - lastAttack < 80) return;
        if (!(mc.crosshairTarget instanceof EntityHitResult hit)) return;

        Entity target = hit.getEntity();
        if (target == null || target == mc.player) return;

        mc.interactionManager.attackEntity(mc.player, target);
        mc.player.swingHand(Hand.MAIN_HAND);
        lastAttack = System.currentTimeMillis();
    }
}
""")

add("src/main/java/dev/asxar/module/impl/render/ESP.java", """package dev.asxar.module.impl.render;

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
""")

add("src/main/java/dev/asxar/module/impl/render/Visuals.java", """package dev.asxar.module.impl.render;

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
""")

add("src/main/java/dev/asxar/module/impl/misc/Optimization.java", """package dev.asxar.module.impl.misc;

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
""")

add("src/main/java/dev/asxar/mixin/SkyColorMixin.java", """package dev.asxar.mixin;

import dev.asxar.module.ModuleManager;
import dev.asxar.module.impl.render.Visuals;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.util.math.Vec3d;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(ClientWorld.class)
public class SkyColorMixin {
    @Inject(method = "getSkyColor", at = @At("HEAD"), cancellable = true)
    private void asxar$sky(Vec3d pos, float delta, CallbackInfoReturnable<Vec3d> cir) {
        Visuals v = (Visuals) ModuleManager.byName("Visuals");
        if (v != null && v.isCustomSky()) {
            cir.setReturnValue(new Vec3d(v.getSkyR(), v.getSkyG(), v.getSkyB()));
        }
    }
}
""")

add("src/main/java/dev/asxar/mixin/EntityCullMixin.java", """package dev.asxar.mixin;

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
""")

add("src/main/java/dev/asxar/gui/LoginScreen.java", """package dev.asxar.gui;

import dev.asxar.auth.AuthManager;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.client.gui.widget.TextFieldWidget;
import net.minecraft.text.Text;

public class LoginScreen extends Screen {
    private TextFieldWidget gmailField;
    private TextFieldWidget passField;
    private String error = "";

    public LoginScreen() {
        super(Text.literal("ASXAR — Kirish"));
    }

    @Override
    protected void init() {
        int cx = this.width / 2;
        int cy = this.height / 2;

        gmailField = new TextFieldWidget(this.textRenderer, cx - 100, cy - 40, 200, 20, Text.literal("Gmail"));
        passField = new TextFieldWidget(this.textRenderer, cx - 100, cy - 10, 200, 20, Text.literal("Parol"));
        this.addDrawableChild(gmailField);
        this.addDrawableChild(passField);

        this.addDrawableChild(ButtonWidget.builder(Text.literal("KIRISH"), b -> {
            if (AuthManager.login(gmailField.getText().trim(), passField.getText())) {
                this.close();
            } else {
                error = "Kirish rad etildi";
            }
        }).dimensions(cx - 100, cy + 30, 200, 20).build());
    }

    @Override
    public void render(DrawContext ctx, int mouseX, int mouseY, float delta) {
        this.renderBackground(ctx, mouseX, mouseY, delta);
        ctx.fill(this.width / 2 - 140, this.height / 2 - 110,
                this.width / 2 + 140, this.height / 2 + 110, 0xF0101014);
        ctx.drawCenteredTextWithShadow(this.textRenderer, "ASXAR", this.width / 2,
                this.height / 2 - 90, 0xFFE01020);
        if (!error.isEmpty()) {
            ctx.drawCenteredTextWithShadow(this.textRenderer, error, this.width / 2,
                    this.height / 2 + 60, 0xFFFF4040);
        }
        super.render(ctx, mouseX, mouseY, delta);
    }

    @Override
    public boolean shouldPause() { return false; }
}
""")

add("src/main/java/dev/asxar/gui/ClickGuiScreen.java", """package dev.asxar.gui;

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
""")

add("src/main/java/dev/asxar/gui/AdminPanelScreen.java", """package dev.asxar.gui;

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
""")

def main():
    created = 0
    for rel, content in FILES.items():
        p = ROOT / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        created += 1
    print(f"[ASXAR] {created} ta fayl yozildi -> {ROOT.resolve()}")

if __name__ == "__main__":
    main()
