FROM chirpstack/chirpstack:4.20.2 AS server
COPY --chmod=644 configuration/chirpstack/chirpstack.toml /etc/chirpstack/chirpstack.toml
COPY --chmod=644 configuration/chirpstack/region_eu433.toml /etc/chirpstack/region_eu433.toml

FROM chirpstack/chirpstack-gateway-bridge:4 AS gateway
COPY --chmod=644 configuration/chirpstack-gateway-bridge/chirpstack-gateway-bridge.toml /etc/chirpstack-gateway-bridge/chirpstack-gateway-bridge.toml
COPY --chmod=644 configuration/chirpstack-gateway-bridge/chirpstack-gateway-bridge-basicstation-eu433.toml /etc/chirpstack-gateway-bridge/chirpstack-gateway-bridge-basicstation-eu433.toml

FROM eclipse-mosquitto:2 AS mqtt
COPY --chmod=644 configuration/mosquitto/config/mosquitto.conf /mosquitto/config/mosquitto.conf
