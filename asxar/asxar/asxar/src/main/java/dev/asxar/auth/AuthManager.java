package dev.asxar.auth;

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
