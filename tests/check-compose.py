"""Render both deployment modes without starting services or reading a local .env."""

import json
import os
from pathlib import Path
import subprocess
import tomllib

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configuration"
UDP = "chirpstack-gateway-bridge"
BASICS = UDP + "-basicstation"


def services(*, prebuilt=False, **variables):
    env = {k: v for k, v in os.environ.items()
           if k in {"HOME", "PATH", "DOCKER_CONFIG", "SYSTEMROOT"}}
    cmd = ["docker", "compose", "-p", "compose-check", "--env-file", os.devnull]
    if prebuilt:
        cmd.extend(["-f", "docker-compose.yml"])
    cmd.extend(["config", "--format", "json"])
    config = subprocess.check_output(cmd, cwd=ROOT, env={**env, **variables})
    return json.loads(config)["services"]


def check_regions():
    regions = sorted((CONFIG / "chirpstack").glob("region_*.toml"))
    assert regions
    for path in regions:
        region = tomllib.loads(path.read_text())["regions"][0]
        name = region["id"]
        assert name == region["gateway"]["backend"]["mqtt"]["topic_prefix"]
        station = CONFIG / UDP / f"{BASICS}-{name}.toml"
        settings = {"GATEWAY_BRIDGE_REGION": name}
        if not station.exists():
            assert name in {"cn779", "ism2400"}
            settings["BASICS_STATION_REPLICAS"] = "0"
        stack = services(**settings)
        assert stack["chirpstack"]["environment"]["GATEWAY_BRIDGE_REGION"] == name
        assert stack[BASICS]["scale"] == int(station.exists())
        assert stack[BASICS]["command"] == ["-c", f"/etc/{UDP}/{station.name}"]
        mqtt = tomllib.loads(station.read_text())["integration"]["mqtt"] if station.exists() else {}
        for topic in ("event", "state", "command"):
            key = f"{topic}_topic_template"
            template = stack[UDP]["environment"]["INTEGRATION__MQTT__" + key.upper()]
            assert template.startswith(name + "/gateway/"), name
            if mqtt:
                assert template == mqtt[key], name
    print(f"Checked {len(regions)} regions")


def check_modes():
    local = services()
    assert local["chirpstack"]["environment"]["GATEWAY_BRIDGE_REGION"] == "eu868"
    assert local["chirpstack"]["ports"][0]["published"] == "8080"
    assert all(port["host_ip"] == "127.0.0.1" for service in local.values()
               for port in service.get("ports", []))
    remote = services(prebuilt=True, CHIRPSTACK_IMAGE_PREFIX="registry.example.org/team/lora",
                      CHIRPSTACK_IMAGE_TAG="release", CHIRPSTACK_HTTP_PORT="9090",
                      CHIRPSTACK_API_SECRET="test-only", GATEWAY_BRIDGE_REGION="us915_0")
    assert remote["chirpstack"]["ports"][0]["published"] == "9090"
    assert remote["chirpstack"]["environment"]["CHIRPSTACK_API_SECRET"] == "test-only"
    targets = {"chirpstack": "server", UDP: "gateway", BASICS: "gateway", "mosquitto": "mqtt"}
    for service, target in targets.items():
        assert local[service]["build"]["target"] == target
        assert local[service]["pull_policy"] == "build"
        assert "build" not in remote[service]
        assert remote[service]["image"] == f"registry.example.org/team/lora/{target}:release"
    for stack in (local, remote):
        mounts = {(k, v["type"], v["source"], v["target"]) for k, service in stack.items()
                  for v in service.get("volumes", [])}
        assert mounts == {("postgres", "volume", "postgresqldata", "/var/lib/postgresql/data"),
                          ("redis", "volume", "redisdata", "/data")}
    print("Checked local builds, registry overrides, port bindings and data volumes")


if __name__ == "__main__":
    check_modes()
    check_regions()
