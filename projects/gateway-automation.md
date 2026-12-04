# Automating gateway recovery and VPS connectivity

I want my home gateway to recover from a restart or software update without having to reconstruct every local change by hand. The new VPS connection gave me a concrete reason to improve that process.

## A tunnel that stayed on the backup uplink

The separate dual-stack WireGuard tunnel connects the VPS to monitoring and backup services at home. During gateway startup it could establish its transport over LTE before the primary IPv6 route was ready. After the routing table returned to the primary WAN, the tunnel retained the previous local source address and continued using the backup path.

Removing the specific PF state did not clear the retained WireGuard source context. Restarting only the affected WireGuard instance restored the intended path. I used that observed recovery mechanism rather than restarting unrelated VPN services or clearing the firewall state table.

## From observation to automatic recovery

I wrote a controller that compares the expected active WAN with the actual tunnel path. It runs separately through the gateway scheduler, waits for startup and route stability, detects a persistent mismatch and limits restart attempts. I first tested detection in dry-run mode, then enabled the live recovery action after unit tests.

WireGuard Failover v2.0 recovered the tunnel during a live test on 4 December 2026. A subsequent real gateway reboot preserved the controller state and history; the automatic restart was followed by successful recovery in 7 seconds, with IPv4 and IPv6 checks showing zero packet loss. This verifies the observed startup/failback scenario. A separate physical primary-WAN-to-LTE-and-back test for this new tunnel remains open.

## Keeping local changes through an upgrade

After upgrading the physical gateway to OPNsense 26.7.10p2, I adapted two local PHP changes to the new upstream originals: the captive-portal IPv6 router-advertisement option and FreeRADIUS API error handling. I preserved upstream fixes, checked syntax and generated configuration, and verified EAP-TLS and RadSec login. The version-aware patch mechanism rejects unknown versions or checksums rather than overwriting unfamiliar files.

I also checked the Intel N305 power limits after reboot. A hardware-specific startup helper restores PL1 to 20 W while keeping PL2 at 35 W; both register readings agreed. This establishes persistence on this hardware, not a universal tuning recipe for other systems.

## Making recovery auditable

The updated custom recovery archive and separate change packages were copied to the NAS and checked by hash. After the control reboots, 45 of 45 selected original files matched their expected recovery reference; new helpers and updated hooks were checked separately. I also checked service and gateway state, SQLite integrity and the authentication path.

The custom archive is not a full disk image, and its integrity check does not prove a complete disaster recovery. The previous Clonezilla image is retained. The early startup patch hook was exercised on actual boots; the future upgrade hook has not yet been exercised by another upgrade. I keep those limits explicit alongside the successful tests.

[Full illustrated article](../docs/pages/gateway-automation.html)

[Earlier physical WAN recovery tests →](../docs/pages/wan-failover-recovery.html) · [BiXssenger service →](../docs/pages/bixssenger.html)
