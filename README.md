# ChirpStack with Docker Compose

Run [ChirpStack v4](https://www.chirpstack.io/) with PostgreSQL, Redis,
Mosquitto, the REST API and two Gateway Bridge instances. The server and
bridges use the same region. The images include the configuration files,
so the Docker host needs no configuration bind mounts.

## Quick start

From a checkout with Docker and the Docker Compose plugin installed, run

```sh
docker compose up -d
docker compose ps -a
```

Open [ChirpStack](http://127.0.0.1:8080/) or the [REST API UI](http://127.0.0.1:8090/).
The first start builds the images locally. No GitHub account or private
registry is required. The `postgres-init` container installs `pg_trgm` and
exits with code 0 on success. The other seven services keep running.

The defaults are for local testing. The example uses a public API secret,
example database credentials and an MQTT broker that allows anonymous
clients. Keep the listeners private. Before connecting external devices,
set a unique secret, change the default admin password, and restrict access
to the listeners. Use MQTT authentication and TLS for untrusted networks.

## Configure a deployment

Copy [`.env.example`](.env.example) to `.env` next to `docker-compose.yml`
or supply the variables in the shell or your stack manager. Keep `.env`
private. Run `docker compose up -d` again to apply changes.

| Variable | Local default | Purpose |
| --- | --- | --- |
| `GATEWAY_BRIDGE_REGION` | `eu868` | ChirpStack region, UDP MQTT prefix and Basics Station config |
| `BASICS_STATION_REPLICAS` | `1` | Set to `0` for UDP only |
| `CHIRPSTACK_HTTP_PORT` | `127.0.0.1:8080` | Web UI and gRPC |
| `REST_API_PORT` | `127.0.0.1:8090` | REST API and its UI |
| `GATEWAY_UDP_PORT` | `127.0.0.1:1700` | Semtech UDP Packet Forwarder |
| `BASICS_STATION_PORT` | `127.0.0.1:3001` | Basics Station |
| `MQTT_PORT` | `127.0.0.1:1883` | Mosquitto |
| `CHIRPSTACK_API_SECRET` | `you-must-replace-this` | Signing secret for login and API tokens |
| `CHIRPSTACK_IMAGE_PREFIX` | Local build | Registry and repository path without a trailing slash, for prebuilt images |
| `CHIRPSTACK_IMAGE_TAG` | `latest` for prebuilt images | Shared tag for `server`, `gateway` and `mqtt` |

Port settings accept `IP:port` or a bare port. A bare port publishes on all
host interfaces. The internal service ports stay fixed. For example, to
accept UDP from a gateway on your LAN, replace the example IP with the
Docker host's LAN address.

```dotenv
GATEWAY_BRIDGE_REGION=us915_0
GATEWAY_UDP_PORT=192.168.1.10:1700
```

Generate a secret once with `openssl rand -base64 32` and store it as
`CHIRPSTACK_API_SECRET`. Reuse it across updates. Changing it invalidates
existing login and API tokens. Avoid sharing rendered Compose output or
putting private values in files copied into the images.

### Regions

Select one of the 39 [region IDs](configuration/chirpstack) by removing
`region_` and `.toml` from the filename. For example, `region_au915_1.toml`
uses `au915_1`. The selection applies at runtime. Changing the region does
not require a different image tag.

There are 37 [Basics Station configurations](configuration/chirpstack-gateway-bridge).
For `cn779` or `ism2400`, use the UDP bridge only. For example, set

```dotenv
GATEWAY_BRIDGE_REGION=cn779
BASICS_STATION_REPLICAS=0
```

## Prebuilt images and Portainer

A normal `docker compose up` automatically loads
[`docker-compose.override.yml`](docker-compose.override.yml) for local builds.
For registry images, select [`docker-compose.yml`](docker-compose.yml)
explicitly. This mode does not build on the deployment host.

1. Publish all three images. The [GitHub Actions workflow](.github/workflows/build-images.yml)
   uses the current repository's lowercase path on GHCR and builds for
   Linux amd64 and arm64. Pushes to `master` and manual runs publish
   `latest` and `sha-<full-commit-id>` tags. Fork owners may need to enable
   Actions and grant the deployment host read access to private packages.
2. In Portainer, deploy from the Git repository using `docker-compose.yml`
   as the Compose path. Leave the local override out of the additional paths.
3. In **Environment variables**, set `CHIRPSTACK_IMAGE_PREFIX` to a path
   such as `ghcr.io/owner/repository` and `CHIRPSTACK_IMAGE_TAG` to a
   published commit tag. Set the secret, region and host ports for your
   environment. The prefix and tag resolve to `<prefix>/server:<tag>`,
   `<prefix>/gateway:<tag>` and `<prefix>/mqtt:<tag>`.
4. Deploy and check the container states. For an existing installation,
   keep the stack name, data volumes and signing secret. Retain the previous
   image tag in case you need to roll back.

To use the same registry mode from the CLI with variables in `.env`, run

```sh
docker compose -f docker-compose.yml config --quiet
docker compose -f docker-compose.yml up -d
```

## Maintenance

- PostgreSQL uses `postgresqldata` and Redis uses `redisdata`. Compose
  prefixes both with the project name. Back up your data before upgrades.
  `docker compose down` retains named volumes. Adding `-v` removes them.
- To import [device profiles](https://github.com/chirpstack/chirpstack-device-profiles)
  locally, install Make and run `make import-device-profiles`.
- After changing packaged configuration, run `docker compose up -d --build`
  locally or publish a new image tag for registry deployments.
- To validate both Compose modes and all region mappings without starting
  containers, run `python3 tests/check-compose.py` with Python 3.11 or later.
