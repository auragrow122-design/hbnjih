package dev.asxar.auth;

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
