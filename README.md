# network-config-pipeline

[![ci](https://github.com/solo-alu/network-config-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/solo-alu/network-config-pipeline/actions/workflows/ci.yml)

A Cisco Modeling Labs (CML) network of two IOL routers and two IOL-L2 switches, managed over SSH through a dedicated management interface on each device, plus a tested config sanitizer.

## Where it stands

| Capability | Status | Since | Evidence |
|---|---|---|---|
| CML lab: 2 IOL routers, 2 IOL-L2 switches, dedicated management interfaces, SSH from my PC to all four devices | ✅ | v0.1.0 | [topology](labs/cml/enauto-core.yaml), [configs](configs/), [stage 0 write-up](docs/stages/stage-0-lab.md) |
| Config sanitizer that redacts secrets and strips certificates, serials and MACs, tested in CI | ✅ | v0.1.0 | [sanitize.py](scripts/sanitize.py), [tests](tests/test_sanitize.py) |

## Topology

```mermaid
flowchart TB
    PC["Windows PC<br/>Hyper-V Default Switch"]
    EXT["External connector<br/>(bridge)"]
    MGMT["Unmanaged switch<br/>management only"]
    R1["r1 · IOL"]
    R2["r2 · IOL"]
    SW1["sw1 · IOL-L2"]
    SW2["sw2 · IOL-L2"]

    PC -.- EXT -.- MGMT
    MGMT -. "e0/3" .- R1
    MGMT -. "e0/3" .- R2
    MGMT -. "e0/3" .- SW1
    MGMT -. "e0/3" .- SW2
    R1 -- "e0/1 ↔ e0/0" --- SW1
    R2 -- "e0/1 ↔ e0/0" --- SW2
    SW1 -- "e0/1 ↔ e0/1" --- SW2
```

Dotted lines carry management traffic only; solid lines are lab links. Each device is managed through `Ethernet0/3`, which is kept off the lab links. The routers' lab-link interfaces are administratively down; this stage configures management only.

| Device | Management interface | Address |
|---|---|---|
| r1 | `Ethernet0/3` | 172.20.112.31/20 |
| r2 | `Ethernet0/3` | 172.20.112.32/20 |
| sw1 | `Vlan99` (`Ethernet0/3` access port in VLAN 99) | 172.20.112.11/20 |
| sw2 | `Vlan99` (`Ethernet0/3` access port in VLAN 99) | 172.20.112.12/20 |

## Run it

1. Install CML Free 2.11 with the reference platform ISO, which provides the IOL images.
2. Import [`labs/cml/enauto-core.yaml`](labs/cml/enauto-core.yaml) and start the lab.
3. Credentials in the configs are `<REDACTED>`; set your own `enable secret` and local user on each device.
4. Generate SSH keys on each device (`crypto key generate rsa modulus 2048`); keys aren't part of a config export.
5. Change the management addresses to match the network your external connector bridges to.

## Repository map

| Path | What it holds |
|---|---|
| `labs/cml/` | CML topology export, with sanitized day-0 configs |
| `configs/` | Sanitized running configs, one file per device |
| `scripts/sanitize.py` | Redacts common IOS secret formats (enable, user, line, SNMP, AAA, routing-protocol, FHRP, NTP, IKE and wireless keys) and removes certificate blocks, serials, MACs and SNMP location/contact |
| `tests/` | pytest tests for the sanitizer and a check that every committed config is sanitized |
| `docs/stages/` | One write-up per stage: what I built, decisions, what broke, how I verified it |
| `docs/adr/` | Short decision records |
| `.github/workflows/ci.yml` | YAML lint, sanitizer tests and a secret scan on every push |
