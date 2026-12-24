package com.corvane.labels;

import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.ObjectInputFilter;
import java.io.ObjectInputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.Executors;

/** Corvane Label Service: previews and prints label layouts. The
 *  portal and the shop call it on the internal network; it has no
 *  sign-in. LAB ONLY.
 *  Model fix for Chapter 21 (F59): a filter allows only the label
 *  classes and what they're made of, and errors name no classes. */
public class LabelService {
    static final String VERSION = "1.4.1";
    /** Everything else is refused before it's built. */
    static final ObjectInputFilter LAYOUTS =
        ObjectInputFilter.Config.createFilter(
            "com.corvane.labels.LabelLayout;com.corvane.labels.Element;"
            + "com.corvane.labels.TextElement;"
            + "com.corvane.labels.BarcodeElement;"
            + "com.corvane.labels.ExternalTool;java.util.ArrayList;"
            + "java.util.CollSer;java.util.ImmutableCollections$List12;"
            + "java.util.ImmutableCollections$ListN;java.lang.Object;"
            + "maxdepth=8;maxrefs=500;maxbytes=262144;!*");

    public static void main(String[] args) throws IOException {
        HttpServer server = HttpServer.create(
            new InetSocketAddress(8090), 0);
        server.createContext("/v1/health", ex -> send(ex, 200,
            "{\"service\":\"Corvane Label Service\",\"version\":\""
            + VERSION + "\"}"));
        server.createContext("/v1/preview", LabelService::preview);
        server.setExecutor(Executors.newFixedThreadPool(8));
        server.start();
        System.out.println("Label Service " + VERSION + " on :8090");
    }

    /** POST a .cvl file; get back what's on the label. */
    static void preview(HttpExchange ex) throws IOException {
        if (!ex.getRequestMethod().equals("POST")) {
            send(ex, 405, "{\"error\":\"Use POST\"}");
            return;
        }
        byte[] body = ex.getRequestBody().readAllBytes();
        try (ObjectInputStream in = new ObjectInputStream(
                new ByteArrayInputStream(body))) {
            in.setObjectInputFilter(LAYOUTS);
            LabelLayout layout = (LabelLayout) in.readObject();
            StringBuilder out = new StringBuilder();
            out.append("{\"name\":").append(json(layout.name))
               .append(",\"size\":\"").append(layout.widthMm).append("x")
               .append(layout.heightMm).append(" mm\",\"elements\":[");
            for (int i = 0; i < layout.elements.size(); i++) {
                if (i > 0) out.append(",");
                out.append(json(layout.elements.get(i).preview()));
            }
            send(ex, 200, out.append("]}").toString());
        } catch (Exception e) {
            System.err.println("preview refused: " + e);
            send(ex, 400, "{\"error\":\"Not a label layout\"}");
        }
    }

    static String json(String s) {
        StringBuilder b = new StringBuilder("\"");
        for (char c : s.toCharArray()) {
            switch (c) {
                case '"' -> b.append("\\\"");
                case '\\' -> b.append("\\\\");
                case '\n' -> b.append("\\n");
                default -> {
                    if (c < 0x20) b.append(String.format("\\u%04x", (int) c));
                    else b.append(c);
                }
            }
        }
        return b.append('"').toString();
    }

    static void send(HttpExchange ex, int status, String body)
            throws IOException {
        byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type", "application/json");
        ex.sendResponseHeaders(status, bytes.length);
        ex.getResponseBody().write(bytes);
        ex.close();
    }
}
