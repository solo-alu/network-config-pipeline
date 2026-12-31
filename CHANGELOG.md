# Changelog

## v0.1.0 (2026-12-29)

Stage 0: the CML lab.

- Two IOL routers and two IOL-L2 switches in CML Free 2.11 on Hyper-V
- Dedicated management interface (`Ethernet0/3`) on each device, through an unmanaged switch and an external connector
- SSH from the PC to all four devices; Telnet refused on the VTY lines
- Config sanitizer with tests, YAML lint and a secret scan in CI
