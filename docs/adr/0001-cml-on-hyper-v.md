# ADR 0001: Run CML on Hyper-V

**Date:** 2026-12-29 · **Status:** accepted

## Context

CML Free officially supports bare metal and VMware. On my Windows 11 PC, Hyper-V and Memory Integrity (virtualization-based security) hold the CPU's virtualization extensions, so VMware couldn't pass VT-x through to the CML VM. Without it, CML refuses to start any node. Making VMware work meant turning Memory Integrity off.

## Decision

Run CML as a Hyper-V Generation 2 VM with nested virtualization exposed to it (`Set-VMProcessor -ExposeVirtualizationExtensions $true`) and MAC address spoofing on its network adapter, connected to the Hyper-V Default Switch.

## Consequences

- Memory Integrity stays on; the host's security settings are unchanged.
- Hyper-V isn't an officially supported CML platform, so a future CML release could break this setup.
- The Default Switch is NAT with a subnet Windows can change after a restart, so management addresses may need to change. A fixed internal switch would remove that problem.
