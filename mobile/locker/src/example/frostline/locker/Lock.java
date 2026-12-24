package example.frostline.locker;

import java.security.MessageDigest;

/** Leif's lock. The code itself is nowhere in the app! */
class Lock {
    static byte[] sha(String s) throws Exception {
        return MessageDigest.getInstance("SHA-256").digest(s.getBytes("UTF-8"));
    }

    static String hex(byte[] b) {
        StringBuilder s = new StringBuilder();
        for (byte x : b) s.append(String.format("%02x", x));
        return s.toString();
    }

    static boolean fits(String code, String lock) throws Exception {
        return code.length() == 6 && hex(sha("frostline-leif:" + code)).equals(lock);
    }

    static String open(String code, String box) throws Exception {
        byte[] k = sha(code + ":contents");
        StringBuilder s = new StringBuilder();
        for (int i = 0; i < box.length() / 2; i++) {
            int b = Integer.parseInt(box.substring(2 * i, 2 * i + 2), 16);
            s.append((char) (b ^ (k[i] & 0xff)));
        }
        return s.toString();
    }
}
