"""
generate_cases.py
------------------
Builds data/cases.csv : 30 hand-crafted Cisco Packet Tracer style network
troubleshooting cases covering VLAN, Gateway, DHCP, DNS, Routing, ACL, NAT
and Wireless faults.

Run once:  python data/generate_cases.py
"""
import csv
from pathlib import Path

CASES = [
    # ---------------- VLAN (5) ----------------
    dict(case_id="NET-001", concept_tag="VLAN", severity="High",
         symptom="PC1 cannot reach Server1 in VLAN 30.",
         topology_note="PC1 -> SW1 (trunk) -> R1 (router-on-a-stick) -> Server1 in VLAN30.",
         show_outputs="GigabitEthernet0/0.10 is up, line protocol is up\nGigabitEthernet0/0.30 is administratively down, line protocol is down",
         expected_fault="Sub-interface Gi0/0.30 is administratively shut down."),
    dict(case_id="NET-002", concept_tag="VLAN", severity="Medium",
         symptom="PC2 in VLAN20 cannot ping PC3, also in VLAN20, on a different switch.",
         topology_note="SW1 (PC2, VLAN20) -- trunk -- SW2 (PC3, VLAN20).",
         show_outputs="SW1# show interfaces trunk\nPort Vlans allowed on trunk\nFa0/1 1-19,21-1005\nSW2# show interfaces trunk\nFa0/1 1-1005",
         expected_fault="VLAN 20 is pruned/not allowed on SW1's trunk allowed-VLAN list."),
    dict(case_id="NET-003", concept_tag="VLAN", severity="Medium",
         symptom="New PC plugged into Fa0/5 gets no connectivity to VLAN10 resources.",
         topology_note="Fa0/5 is an access port meant for VLAN10.",
         show_outputs="SW1# show interfaces fa0/5 switchport\nAdministrative Mode: static access\nAccess Mode VLAN: 1 (default)",
         expected_fault="Port Fa0/5 is still assigned to default VLAN1 instead of VLAN10."),
    dict(case_id="NET-004", concept_tag="VLAN", severity="Low",
         symptom="Inter-VLAN routing works for VLAN10 and VLAN20 but not VLAN99 (management).",
         topology_note="L3 switch with SVIs for VLAN10, VLAN20, VLAN99.",
         show_outputs="interface Vlan99\n Vlan99 is down, line protocol is down\n no ip address",
         expected_fault="SVI Vlan99 has no IP address configured and is down."),
    dict(case_id="NET-005", concept_tag="VLAN", severity="High",
         symptom="Two PCs in the same VLAN on different switches cannot see each other, ping times out.",
         topology_note="SW1 -- SW2 link carries VLAN10 traffic.",
         show_outputs="SW1# show vlan brief\n10 Sales active Fa0/1\nSW2# show vlan brief\n(VLAN 10 missing from output)",
         expected_fault="VLAN 10 does not exist in the VLAN database on SW2."),

    # ---------------- Default Gateway (4) ----------------
    dict(case_id="NET-006", concept_tag="Gateway", severity="High",
         symptom="PC1 has a valid IP but cannot reach any network outside its own subnet.",
         topology_note="PC1: 192.168.10.5/24, Gateway configured as 192.168.1.1.",
         show_outputs="PC1> ipconfig\nIP: 192.168.10.5  Mask: 255.255.255.0  Gateway: 192.168.1.1",
         expected_fault="Default gateway 192.168.1.1 is not in the same subnet as the PC (192.168.10.0/24)."),
    dict(case_id="NET-007", concept_tag="Gateway", severity="Medium",
         symptom="PC2 can ping other devices in its own VLAN but not the internet.",
         topology_note="PC2 in VLAN20, R1 sub-interface Gi0/0.20 is the intended gateway.",
         show_outputs="PC2> ipconfig\nGateway: 0.0.0.0",
         expected_fault="No default gateway configured on PC2."),
    dict(case_id="NET-008", concept_tag="Gateway", severity="Medium",
         symptom="Server1 unreachable from remote VLAN even though local VLAN devices reach it fine.",
         topology_note="Server1 static IP 192.168.30.10/24.",
         show_outputs="Server1> ipconfig\nGateway: 192.168.30.254 (SVI is 192.168.30.1)",
         expected_fault="Server1's configured gateway (.254) does not match the actual router/SVI address (.1)."),
    dict(case_id="NET-009", concept_tag="Gateway", severity="Low",
         symptom="Laptop on VLAN40 (guest) cannot reach any other VLAN.",
         topology_note="R1 has sub-interface Gi0/1.40 for VLAN40.",
         show_outputs="interface GigabitEthernet0/1.40\n encapsulation dot1Q 40\n ip address 192.168.40.1 255.255.255.0 (no shutdown present, up/up)",
         expected_fault="Gateway itself is fine; issue traced to PC static gateway mismatch (see evidence for exact IP typo)."),

    # ---------------- DHCP (4) ----------------
    dict(case_id="NET-010", concept_tag="DHCP", severity="High",
         symptom="PC3 shows an Automatic Private IP Address (169.254.x.x) and no connectivity.",
         topology_note="PC3 set to obtain IP automatically, DHCP server is R1.",
         show_outputs="R1# show ip dhcp pool\nPool VLAN10 not found\nR1# show run | section dhcp\n(no ip dhcp pool VLAN10 block present)",
         expected_fault="DHCP pool for VLAN10 is missing/not configured on R1."),
    dict(case_id="NET-011", concept_tag="DHCP", severity="Medium",
         symptom="PCs in VLAN20 get IP addresses from the wrong subnet (192.168.10.x instead of 192.168.20.x).",
         topology_note="R1 has two DHCP pools, VLAN10 and VLAN20.",
         show_outputs="ip dhcp pool VLAN20\n network 192.168.10.0 255.255.255.0",
         expected_fault="DHCP pool VLAN20 is configured with the VLAN10 network by mistake."),
    dict(case_id="NET-012", concept_tag="DHCP", severity="Medium",
         symptom="Only the first 5 PCs on VLAN30 get an IP address, the rest fail.",
         topology_note="DHCP pool VLAN30 covers 192.168.30.0/28 (small range).",
         show_outputs="ip dhcp pool VLAN30\n network 192.168.30.0 255.255.255.240",
         expected_fault="Subnet mask /28 gives too small a DHCP address pool (only 14 usable hosts) for the VLAN."),
    dict(case_id="NET-013", concept_tag="DHCP", severity="Low",
         symptom="PC gets an IP address but the DNS server field is blank.",
         topology_note="DHCP pool VLAN10 configured.",
         show_outputs="ip dhcp pool VLAN10\n network 192.168.10.0 255.255.255.0\n default-router 192.168.10.1\n (no dns-server line)",
         expected_fault="dns-server option missing from the DHCP pool configuration."),

    # ---------------- DNS (3) ----------------
    dict(case_id="NET-014", concept_tag="DNS", severity="Medium",
         symptom="PC can ping Server1 by IP (192.168.50.10) but 'ping server1.netsage.local' fails.",
         topology_note="Server1 also runs the DNS service on this topology.",
         show_outputs="PC> nslookup server1.netsage.local\nDNS request timed out.",
         expected_fault="DNS server IP is unreachable or DNS service is not started on Server1."),
    dict(case_id="NET-015", concept_tag="DNS", severity="Low",
         symptom="Name resolution works for server1 but not for server2, both on the same DNS server.",
         topology_note="DNS server hosts A records for server1 and server2.",
         show_outputs="DNS Service records:\nserver1.netsage.local -> 192.168.50.10\n(server2 record absent)",
         expected_fault="A record for server2.netsage.local is missing on the DNS server."),
    dict(case_id="NET-016", concept_tag="DNS", severity="Medium",
         symptom="Every PC in the lab resolves names to the wrong server after a recent change.",
         topology_note="PCs point to DNS at 192.168.50.10.",
         show_outputs="PC> ipconfig\nDNS Server: 192.168.50.20",
         expected_fault="DHCP pool is now handing out the wrong DNS server IP (.20 instead of .10)."),

    # ---------------- Routing (5) ----------------
    dict(case_id="NET-017", concept_tag="Routing", severity="High",
         symptom="PCs on VLAN10 (connected to R1) cannot reach PCs on VLAN20 (connected to R2).",
         topology_note="R1 and R2 connected via a serial link, static routing used.",
         show_outputs="R1# show ip route\n(no route to 192.168.20.0/24 present)",
         expected_fault="Missing static route on R1 toward the 192.168.20.0/24 network via R2."),
    dict(case_id="NET-018", concept_tag="Routing", severity="High",
         symptom="OSPF neighbors between R1 and R2 never form (state stuck at INIT/EXSTART).",
         topology_note="Both routers in OSPF area 0 on a shared link.",
         show_outputs="R1# show ip ospf interface brief\nProcess ID 1, Area 0, MTU 1500\nR2# show ip ospf interface brief\nProcess ID 1, Area 0, MTU 1400",
         expected_fault="MTU mismatch between R1 (1500) and R2 (1400) is blocking the OSPF adjacency at EXSTART."),
    dict(case_id="NET-019", concept_tag="Routing", severity="Medium",
         symptom="Static route was added but traffic to 192.168.40.0/24 still fails.",
         topology_note="R1 needs a route to 192.168.40.0/24 via next-hop 10.0.0.2.",
         show_outputs="R1# show run | include ip route\nip route 192.168.40.0 255.255.255.0 10.0.0.20",
         expected_fault="Next-hop IP typo: route points to 10.0.0.20 instead of the correct 10.0.0.2."),
    dict(case_id="NET-020", concept_tag="Routing", severity="Medium",
         symptom="RIP is configured but R2 does not learn any routes from R1.",
         topology_note="Both routers running RIPv2.",
         show_outputs="R1# show ip protocols\nNetwork 192.168.10.0\n(network 10.0.0.0 not advertised)",
         expected_fault="The transit network (10.0.0.0) between R1 and R2 is not included in the RIP 'network' statement."),
    dict(case_id="NET-021", concept_tag="Routing", severity="High",
         symptom="Default route exists but internet-bound traffic from VLAN10 is still dropped.",
         topology_note="R1 default route points toward the ISP-facing interface.",
         show_outputs="R1# show ip interface brief\nGigabitEthernet0/2  unassigned  YES  NVRAM  administratively down  down",
         expected_fault="The WAN-facing interface Gi0/2 used by the default route is administratively down."),

    # ---------------- ACL (4) ----------------
    dict(case_id="NET-022", concept_tag="ACL", severity="High",
         symptom="PC1 (192.168.10.5) cannot reach Server1 (192.168.30.10) even though routing is fine.",
         topology_note="An ACL is applied inbound on R1's Gi0/0.30 sub-interface.",
         show_outputs="R1# show access-lists\nExtended IP access list BLOCK_SALES\n 10 deny ip 192.168.10.0 0.0.0.255 any\n 20 permit ip any any",
         expected_fault="ACL BLOCK_SALES explicitly denies the 192.168.10.0/24 subnet before the final permit."),
    dict(case_id="NET-023", concept_tag="ACL", severity="Medium",
         symptom="Telnet to R2 from the admin VLAN is refused despite correct password.",
         topology_note="ACL 10 restricts VTY access.",
         show_outputs="R2# show run | section vty\naccess-class 10 in\nR2# show access-lists 10\n10 permit 192.168.99.10",
         expected_fault="VTY access-class 10 only permits a single host (192.168.99.10); the admin PC's actual IP is not in the list."),
    dict(case_id="NET-024", concept_tag="ACL", severity="Medium",
         symptom="Web traffic (HTTP) to Server1 works, but HTTPS traffic is silently dropped.",
         topology_note="Extended ACL applied outbound toward Server1.",
         show_outputs="R1# show access-lists\n10 permit tcp any host 192.168.30.10 eq 80\n20 deny ip any any",
         expected_fault="ACL permits only TCP port 80 (HTTP); port 443 (HTTPS) is not permitted and hits the implicit/explicit deny."),
    dict(case_id="NET-025", concept_tag="ACL", severity="Low",
         symptom="ACL was configured to block only VLAN10 from reaching Server1, but VLAN20 is also blocked.",
         topology_note="Standard ACL applied instead of extended.",
         show_outputs="R1# show access-lists\nStandard IP access list 1\n 10 deny 192.168.10.0 0.0.0.255\n 20 deny any",
         expected_fault="A standard ACL (matches source only) with a trailing 'deny any' blocks all other traffic too, including VLAN20."),

    # ---------------- NAT (3) ----------------
    dict(case_id="NET-026", concept_tag="NAT", severity="High",
         symptom="Internal PCs cannot browse the internet even though the ISP link is up.",
         topology_note="R1 configured for PAT (NAT overload) toward the ISP.",
         show_outputs="R1# show run | include ip nat\n(no 'ip nat inside' / 'ip nat outside' interface commands present)",
         expected_fault="NAT is defined (access-list + pool) but not actually applied to the inside/outside interfaces."),
    dict(case_id="NET-027", concept_tag="NAT", severity="Medium",
         symptom="NAT overload is applied but PCs still cannot reach the internet.",
         topology_note="R1 uses 'ip nat inside source list 1 interface Gi0/2 overload'.",
         show_outputs="R1# show ip nat translations\n(no translations shown after ping to 8.8.8.8)\nR1# show access-lists 1\nStandard IP access list 1\n 10 deny 192.168.10.0 0.0.0.255",
         expected_fault="ACL 1 used by the NAT statement denies the source network instead of permitting it."),
    dict(case_id="NET-028", concept_tag="NAT", severity="Medium",
         symptom="Server1 needs to be reachable from the internet on port 80, but external users get connection refused.",
         topology_note="Static NAT / port-forward expected on R1 for Server1.",
         show_outputs="R1# show run | include ip nat inside source static\n(no static NAT entry for 192.168.30.10 found)",
         expected_fault="Static NAT (port-forward) entry for Server1's port 80 was never configured on R1."),

    # ---------------- Wireless (2) ----------------
    dict(case_id="NET-029", concept_tag="Wireless", severity="Medium",
         symptom="Laptop cannot see the lab Wi-Fi SSID 'NetSage-Lab' at all.",
         topology_note="WRT300N access point serving VLAN10 wirelessly.",
         show_outputs="AP config:\nSSID Broadcast: Disabled\nSSID: NetSage-Lab",
         expected_fault="SSID broadcast is disabled on the access point, so the network is hidden."),
    dict(case_id="NET-030", concept_tag="Wireless", severity="Low",
         symptom="Laptop sees the SSID and connects, but has no IP address and no internet.",
         topology_note="AP bridges wireless clients onto VLAN10 where DHCP is available.",
         show_outputs="AP config:\nSecurity Mode: WPA2-PSK\nPassphrase: ********\nLaptop status: Associated, Authentication: Failed",
         expected_fault="Wrong WPA2 passphrase entered on the laptop, so it never fully associates to pull a DHCP lease."),
]

FIELDS = ["case_id", "symptom", "topology_note", "concept_tag", "severity", "show_outputs", "expected_fault"]

def main():
    out_path = Path(__file__).parent / "cases.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for c in CASES:
            writer.writerow(c)
    print(f"Wrote {len(CASES)} cases to {out_path}")

if __name__ == "__main__":
    main()
