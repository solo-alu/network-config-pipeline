# Stage 0: the CML lab

**Result:** four IOL devices in Cisco Modeling Labs, each reachable over SSH from my Windows PC on a dedicated management path. Tagged `v0.1.0`.

## What I built

- **Devices:** two IOL routers (`r1`, `r2`) and two IOL-L2 switches (`sw1`, `sw2`) in CML Free 2.11, running on Hyper-V.
- **Lab links:** `r1 e0/1 ↔ sw1 e0/0`, `r2 e0/1 ↔ sw2 e0/0`, `sw1 e0/1 ↔ sw2 e0/1`. The routers' lab-link interfaces are administratively down; this stage configures management only.
- **Management:** an external connector in bridge mode feeds an unmanaged switch, which connects to `Ethernet0/3` on every device. Routers address `e0/3` directly; switches use an SVI on VLAN 99 with `e0/3` as an access port in that VLAN.
- **Access:** a domain name and RSA keys for SSH, a local user, and `login local` with `transport input ssh` on the VTY lines, so Telnet is refused.

Exported topology: [`labs/cml/enauto-core.yaml`](../../labs/cml/enauto-core.yaml). Running configs: [`configs/`](../../configs/).

## Decisions and trade-offs

- **A dedicated management interface (`e0/3`).** Management traffic stays off the lab links, so a change to a router's lab interfaces or routing doesn't touch the SSH path. It isn't fully out-of-band: there's no management VRF, and the switches rely on VLAN 99.
- **IOL and IOL-L2.** These are the router and switch images in CML Free's reference platform. They're small and boot fast, and four of them stay within CML Free's 5-node limit.
- **CML on Hyper-V.** See [ADR 0001](../adr/0001-cml-on-hyper-v.md).

## What broke, and how I fixed it

| Symptom | Cause | Fix | Verified |
|---|---|---|---|
| CML refused to start any node: virtualization disabled | VMware couldn't expose VT-x to the CML VM while Windows Memory Integrity (VBS) was on | Rebuilt CML as a Hyper-V VM with nested virtualization enabled and MAC address spoofing on | All four IOL nodes boot |
| No ping to `r1` after setting `192.168.100.31` | The external connector bridges to the Hyper-V Default Switch, which uses `172.20.112.0/20`, not `192.168.100.0/24` | Readdressed management into `172.20.112.0/20` | `ping` from the PC succeeds |
| `%CDP-4-NATIVE_VLAN_MISMATCH` while configuring `sw2` | CDP crosses the unmanaged switch; `sw1 e0/3` was already in VLAN 99 and `sw2 e0/3` was still in VLAN 1 | Put `sw2 e0/3` in VLAN 99 to match | Message stopped |
| SSH rejected the password | Logged in as `admin`; the local user is `solo` | Used the right username | Login succeeds |
| SSH timed out although ping worked | Typo in the address: `172.22.112.31` instead of `172.20.112.31` | Corrected the address | `ssh solo@172.20.112.31` connects |
| `Host key verification failed` | The PC had a stored host key for that address that didn't match the device | Removed the old entry with `ssh-keygen -R <address>` | SSH connects and stores the new key |

## Known limitation

The Hyper-V Default Switch can pick a different subnet after Windows restarts. If that happens, the management addresses stop working until they're readdressed.

## How I verified it

From the Windows PC: `ping` and `ssh solo@<address>` to all four management addresses, plus `show ip interface brief` on each device.
