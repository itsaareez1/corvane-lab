# Chapter 21: Corvane Label Service 1.4.0, the Java service that
# previews and prints label layouts. Its Java runtime is copied from
# the lab's Kali image (Debian's OpenJDK 25), so building it needs no
# downloads. It compiles its source when it starts, so a fixed copy
# can be mounted over /opt/labels/src (compose.ch21-fix.yaml).
# LAB ONLY: deliberately vulnerable.
FROM corvane-kali:latest AS jdk

FROM debian:13
COPY --from=jdk /usr/lib/jvm/java-25-openjdk-arm64 /usr/lib/jvm/java-25-openjdk-arm64
COPY --from=jdk /etc/java-25-openjdk /etc/java-25-openjdk
RUN ln -s /usr/lib/jvm/java-25-openjdk-arm64/bin/java /usr/local/bin/java \
 && useradd --system --uid 10002 --home /opt/labels labels
COPY src /opt/labels/src
COPY Build.java /opt/labels/
COPY bin/barcode /opt/labels/bin/barcode
USER labels
EXPOSE 8090
CMD ["sh", "-c", "java /opt/labels/Build.java /opt/labels/src /tmp/classes && exec java -cp /tmp/classes com.corvane.labels.LabelService"]
