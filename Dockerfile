FROM chirpstack/chirpstack:4.20.2 AS server
COPY --chown=nobody:nogroup configuration/chirpstack/chirpstack.toml configuration/chirpstack/region_*.toml /etc/chirpstack/

FROM chirpstack/chirpstack-gateway-bridge:4 AS gateway
COPY --chown=nobody:nogroup configuration/chirpstack-gateway-bridge/chirpstack-gateway-bridge*.toml /etc/chirpstack-gateway-bridge/

FROM eclipse-mosquitto:2 AS mqtt
COPY --chmod=0644 configuration/mosquitto/config/mosquitto.conf /mosquitto/config/mosquitto.conf
