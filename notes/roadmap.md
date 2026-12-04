# Projects I'm planning

Some ideas come from things I still want to improve in the running network. Others are technologies I've been curious about for a while. This is the list I come back to when I have time to work on the lab.

## Getting more out of the current setup

### IPv6 after a real prefix change

WireGuard and NPTv6 work with the current delegated prefix. I want to see what happens when my provider changes it, including the DNS updates and what the mobile clients experience after reconnecting.

[Current IPv6 setup →](../docs/pages/opnsense-ipv6.html)

### Restoring services from backup

I have checked the OPNsense Clonezilla image and custom recovery archive, including the later PF hotfix package, but have not yet restored the image. I also want to restore individual NAS applications, Proxmox guest data and Windows certificate services in controlled tests.

[NAS work →](../docs/pages/nas-services-operations.html)

### Testing the paths that should be blocked

The lab networks are separated through bridges and firewall rules. I want to go through the possible IPv4 and IPv6 paths systematically, including management access, VPNs and connections between virtual firewalls.

[Firewall tests so far →](../docs/pages/lab-operational-method.html)

### Certificate renewals and old device identities

Windows, Kubuntu and managed Android devices can authenticate with certificates. I want to improve automatic replacement and revocation, especially when Android requests another SCEP identity while receiving a Wi-Fi profile.

[Client certificate work →](../docs/pages/linux-mobile-identity.html)

## Other firewall and router systems

I've already tried several free or restricted virtual editions in Proxmox. I'd like to learn the full policy and management workflows of some commercial products, using the same Windows and Linux test clients. The available trials and features will determine what I can actually run.

### FortiGate-VM

I've used the restricted free edition. A broader evaluation would let me spend more time with FortiGuard inspection, SD-WAN, VPN and VDOMs.

### Palo Alto VM-Series

I want to learn PAN-OS zones, App-ID, security profiles and how policy decisions appear in the logs.

### Juniper vSRX

Junos, security zones, routing, NAT and VPN behavior are the main reasons I want to try it.

### Check Point CloudGuard

I'm interested in the separation between management, policy installation and inspection on the virtual gateway.

### SonicWall NSv

Another opportunity to compare firewall administration, VPNs and threat-prevention policies.

### Cisco Catalyst 8000V

This is a virtual router rather than a traditional NGFW. I'd use it to learn more about IOS XE, dynamic routing and WAN scenarios.

Of these, FortiGate-VM is already installed in its free edition. The wider evaluations are still on my list.

## More ways to test the network

### IPv6-only virtual router

The [IPv6-only VLAN](../docs/pages/ipv6-only-lab.html) now works with real Windows and Android Wi-Fi clients. I want to connect the OPNsense test clone, confirm its WAN interface and DHCPv6 delegated /64, then try native IPv6 and NAT64 behind a separate LAN. The isolation tests still need to cover blocked paths.

### A physical Wi-Fi test network

The UniFi IPv6-only test SSID is working with real clients. I still want a separate Cudy access point for NAC and captive-portal testing, without touching the main enterprise Wi-Fi.

### PacketFence beyond the guest portal

The [PacketFence guest-registration test](../docs/pages/packetfence-nac.html) works after a locally applied upstream backport. RADIUS/802.1X, dynamic VLAN assignment, Security Events and physical clients still need independent tests. UniFi RADIUS Accounting and targeted Disconnect already work in the main EAP-TLS setup, but live VLAN changes through CoA remain untested.

### BGP and FRR

I'd like to set up a small routing lab and watch how prefixes and routes change when a link or neighbor disappears.

## More Zenarmor experiments

I already use Zenarmor on the OPNsense gateway and have tested policy-based blocking. There's more I want to investigate, especially how inspection behaves with encrypted traffic and what information its reports provide.

### TLS inspection

The initial two-domain full TLS inspection pilot passed. Next I want to understand the DNS-enrichment bypass, check client trust and application pinning in controlled cases, and verify QUIC and exceptions without broadening inspection to all traffic.

### Filtering policies and reporting

Try different application and web-category policies on test clients, check exceptions and false positives, and compare live sessions and reports with what I see from the client.

### Interaction with Suricata

Look at how Zenarmor's policy decisions and Suricata IPS events relate to the same controlled traffic, without treating the two engines as if they do identical jobs.

### Inspection performance

Multi-core and native Netmap experiments caused crashes, so I returned to routed Emulated Netmap without multi-core. Further comparisons need a safe test environment and a stable engine; I do not have a valid comparative throughput result yet.

[Zenarmor work and test ideas →](../docs/pages/zenarmor.html)   [The Netmap investigation →](../docs/pages/zenarmor-multicore.html)

---

## Next checks for the messaging service and gateway

I want to verify scheduled Restic backups, restore the expanded messaging stack in isolation, test real relay-only and mobile-call behavior and check recovery on more clients. For the new VPS tunnel, the physical WAN/LTE transition and complete clean-host cutover still need separate tests. I will not repeat disruptive Zenarmor stress tests until vendor engineering asks for more evidence.
