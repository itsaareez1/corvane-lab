# Chapter 34: the tester's machine at Sam's rig. Kali from Chapter 2 plus
# the MQTT clients, copied from the bench image, so nothing is downloaded.
FROM corvane-bench:ch34 AS mqtt
FROM corvane-kali:latest
USER root
COPY --from=mqtt /usr/bin/mosquitto_sub /usr/bin/mosquitto_pub /usr/bin/
COPY --from=mqtt /usr/lib/*-linux-gnu/libmosquitto.so.1 \
  /usr/lib/*-linux-gnu/libcjson.so.1 /usr/local/lib/
RUN ldconfig && ldd /usr/bin/mosquitto_sub | grep -c "not found" | grep -qx 0
