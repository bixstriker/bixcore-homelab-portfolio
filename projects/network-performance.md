# 10GbE routing and performance troubleshooting

I wanted to understand where the limits of my 10GbE network actually were. Instead of relying on the link speed, I separated routing, traffic inspection and direct client-to-client tests.

## A routing baseline without the inspection engine

On 2 December 2026 I measured one-way TCP throughput through OPNsense with the Zenarmor inspection engine stopped. With 8 parallel streams over 90 seconds, the receiver reached 9.34 Gbit/s on IPv4 and 9.25 Gbit/s on IPv6. These are measured results for this configuration, not a guarantee of VPN, IPS or inspection throughput.

## What changes when inspection is enabled

In the normal single-core Emulated Netmap mode I completed a 5-minute IPv4 run at 1.5 Gbit/s in each direction and a 10-minute IPv6 run at 1.2 Gbit/s in each direction. The total rates were therefore 3 and 2.4 Gbit/s respectively. These are bounded duplex tests, not one-way rates.

At a target of 1.8 Gbit/s in each IPv6 direction, two 21-second worker stalls occurred. I captured the logs and a core dump and sent the evidence to vendor support. Support confirmed abnormal worker termination and escalated it to engineering. CPU saturation and memory pressure are possible contributing factors, not a proven cause. I stopped further disruptive stress testing.

## Following the dropped packets

I compared NetISR queue-drop counters, NIC receive misses, pause frames, per-core utilization and worker process state rather than changing every tuning parameter at once. I raised the IPv4 and IPv6 queue limits to 4096. During a separate 1 Gbit/s per direction test, the gateway uplink recorded 511 additional receive misses in each of two runs.

After enabling IEEE 802.3x Flow Control specifically on the gateway-to-switch link, I recorded no further receive misses or queue drops in repeat runs of 300 and 900 seconds, and no worker restart. I did not enable pause-frame handling globally. The result supports that link-specific change for the tested workload; it does not resolve the inspection-worker stalls.

## A direct link tells a different story

To separate endpoint limitations from gateway behavior, I connected two Windows machines directly. With 4 RSS queues on each side and MTU 1500, the IPv6 duplex run reached 9.07 and 8.64 Gbit/s, or 17.71 Gbit/s combined. This is a separate direct-link test, not traffic routed through OPNsense.

Jumbo frames with MTU 9000 passed the packet-size checks but reduced the combined TCP result in these runs, so I returned to MTU 1500. File-copy tests also showed asymmetry. Storage, caching, client drivers and SMB behavior still need to be isolated before I can attribute it to a single component.

## What I can conclude

The gateway can route close to the 10GbE line rate in the measured one-way profile without the inspection engine. Inspection has a separate performance and stability envelope, and multi-core versus single-core comparison remains unresolved. I keep the measurements dated and preserve the original test conditions rather than treating a short benchmark as a service guarantee.

[Full illustrated article](../docs/pages/network-performance.html)

[Earlier Netmap investigation →](../docs/pages/zenarmor-multicore.html) · [Gateway maintenance and recovery →](../docs/pages/gateway-automation.html)
