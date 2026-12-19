
# ChirpStack Server
FROM chirpstack/chirpstack:4.20.2 AS server

USER root

RUN mkdir -p /etc/chirpstack

COPY configuration/chirpstack/chirpstack.toml /etc/chirpstack/chirpstack.toml
COPY configuration/chirpstack/region_eu433.toml /etc/chirpstack/region_eu433.toml

RUN chown -R nobody:nogroup /etc/chirpstack && \
    chmod 755 /etc/chirpstack && \
    chmod 644 /etc/chirpstack/*.toml

USER nobody:nogroup


# ChirpStack Gateway Bridge
FROM chirpstack/chirpstack-gateway-bridge:4 AS gateway

USER root

RUN mkdir -p /etc/chirpstack-gateway-bridge

COPY configuration/chirpstack-gateway-bridge/chirpstack-gateway-bridge.toml /etc/chirpstack-gateway-bridge/chirpstack-gateway-bridge.toml

COPY configuration/chirpstack-gateway-bridge/chirpstack-gateway-bridge-basicstation-eu433.toml /etc/chirpstack-gateway-bridge/chirpstack-gateway-bridge-basicstation-eu433.toml

RUN chown -R root:root /etc/chirpstack-gateway-bridge && \
    chmod 755 /etc/chirpstack-gateway-bridge && \
    chmod 644 /etc/chirpstack-gateway-bridge/*.toml

USER nobody:nogroup

RUN test -r /etc/chirpstack-gateway-bridge/chirpstack-gateway-bridge.toml && \
    test -r /etc/chirpstack-gateway-bridge/chirpstack-gateway-bridge-basicstation-eu433.toml


# MQTT Broker
FROM eclipse-mosquitto:2 AS mqtt

COPY --chmod=644 configuration/mosquitto/config/mosquitto.conf /mosquitto/config/mosquitto.conf
