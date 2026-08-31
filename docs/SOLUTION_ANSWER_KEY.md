# NetSage AI — Solution / Answer Key

Use this to verify each diagnosis before you Approve, Edit, or Reject in the dashboard.

---

## NET-001 — VLAN (High)

**Symptom:** PC1 cannot reach Server1 in VLAN 30.

**Expected Fault (correct answer):** Sub-interface Gi0/0.30 is administratively shut down.


## NET-002 — VLAN (Medium)

**Symptom:** PC2 in VLAN20 cannot ping PC3, also in VLAN20, on a different switch.

**Expected Fault (correct answer):** VLAN 20 is pruned/not allowed on SW1's trunk allowed-VLAN list.


## NET-003 — VLAN (Medium)

**Symptom:** New PC plugged into Fa0/5 gets no connectivity to VLAN10 resources.

**Expected Fault (correct answer):** Port Fa0/5 is still assigned to default VLAN1 instead of VLAN10.


## NET-004 — VLAN (Low)

**Symptom:** Inter-VLAN routing works for VLAN10 and VLAN20 but not VLAN99 (management).

**Expected Fault (correct answer):** SVI Vlan99 has no IP address configured and is down.


## NET-005 — VLAN (High)

**Symptom:** Two PCs in the same VLAN on different switches cannot see each other, ping times out.

**Expected Fault (correct answer):** VLAN 10 does not exist in the VLAN database on SW2.


## NET-006 — Gateway (High)

**Symptom:** PC1 has a valid IP but cannot reach any network outside its own subnet.

**Expected Fault (correct answer):** Default gateway 192.168.1.1 is not in the same subnet as the PC (192.168.10.0/24).


## NET-007 — Gateway (Medium)

**Symptom:** PC2 can ping other devices in its own VLAN but not the internet.

**Expected Fault (correct answer):** No default gateway configured on PC2.


## NET-008 — Gateway (Medium)

**Symptom:** Server1 unreachable from remote VLAN even though local VLAN devices reach it fine.

**Expected Fault (correct answer):** Server1's configured gateway (.254) does not match the actual router/SVI address (.1).


## NET-009 — Gateway (Low)

**Symptom:** Laptop on VLAN40 (guest) cannot reach any other VLAN.

**Expected Fault (correct answer):** Gateway itself is fine; issue traced to PC static gateway mismatch (see evidence for exact IP typo).


## NET-010 — DHCP (High)

**Symptom:** PC3 shows an Automatic Private IP Address (169.254.x.x) and no connectivity.

**Expected Fault (correct answer):** DHCP pool for VLAN10 is missing/not configured on R1.


## NET-011 — DHCP (Medium)

**Symptom:** PCs in VLAN20 get IP addresses from the wrong subnet (192.168.10.x instead of 192.168.20.x).

**Expected Fault (correct answer):** DHCP pool VLAN20 is configured with the VLAN10 network by mistake.


## NET-012 — DHCP (Medium)

**Symptom:** Only the first 5 PCs on VLAN30 get an IP address, the rest fail.

**Expected Fault (correct answer):** Subnet mask /28 gives too small a DHCP address pool (only 14 usable hosts) for the VLAN.


## NET-013 — DHCP (Low)

**Symptom:** PC gets an IP address but the DNS server field is blank.

**Expected Fault (correct answer):** dns-server option missing from the DHCP pool configuration.


## NET-014 — DNS (Medium)

**Symptom:** PC can ping Server1 by IP (192.168.50.10) but 'ping server1.netsage.local' fails.

**Expected Fault (correct answer):** DNS server IP is unreachable or DNS service is not started on Server1.


## NET-015 — DNS (Low)

**Symptom:** Name resolution works for server1 but not for server2, both on the same DNS server.

**Expected Fault (correct answer):** A record for server2.netsage.local is missing on the DNS server.


## NET-016 — DNS (Medium)

**Symptom:** Every PC in the lab resolves names to the wrong server after a recent change.

**Expected Fault (correct answer):** DHCP pool is now handing out the wrong DNS server IP (.20 instead of .10).


## NET-017 — Routing (High)

**Symptom:** PCs on VLAN10 (connected to R1) cannot reach PCs on VLAN20 (connected to R2).

**Expected Fault (correct answer):** Missing static route on R1 toward the 192.168.20.0/24 network via R2.


## NET-018 — Routing (High)

**Symptom:** OSPF neighbors between R1 and R2 never form (state stuck at INIT/EXSTART).

**Expected Fault (correct answer):** MTU mismatch between R1 (1500) and R2 (1400) is blocking the OSPF adjacency at EXSTART.


## NET-019 — Routing (Medium)

**Symptom:** Static route was added but traffic to 192.168.40.0/24 still fails.

**Expected Fault (correct answer):** Next-hop IP typo: route points to 10.0.0.20 instead of the correct 10.0.0.2.


## NET-020 — Routing (Medium)

**Symptom:** RIP is configured but R2 does not learn any routes from R1.

**Expected Fault (correct answer):** The transit network (10.0.0.0) between R1 and R2 is not included in the RIP 'network' statement.


## NET-021 — Routing (High)

**Symptom:** Default route exists but internet-bound traffic from VLAN10 is still dropped.

**Expected Fault (correct answer):** The WAN-facing interface Gi0/2 used by the default route is administratively down.


## NET-022 — ACL (High)

**Symptom:** PC1 (192.168.10.5) cannot reach Server1 (192.168.30.10) even though routing is fine.

**Expected Fault (correct answer):** ACL BLOCK_SALES explicitly denies the 192.168.10.0/24 subnet before the final permit.


## NET-023 — ACL (Medium)

**Symptom:** Telnet to R2 from the admin VLAN is refused despite correct password.

**Expected Fault (correct answer):** VTY access-class 10 only permits a single host (192.168.99.10); the admin PC's actual IP is not in the list.


## NET-024 — ACL (Medium)

**Symptom:** Web traffic (HTTP) to Server1 works, but HTTPS traffic is silently dropped.

**Expected Fault (correct answer):** ACL permits only TCP port 80 (HTTP); port 443 (HTTPS) is not permitted and hits the implicit/explicit deny.


## NET-025 — ACL (Low)

**Symptom:** ACL was configured to block only VLAN10 from reaching Server1, but VLAN20 is also blocked.

**Expected Fault (correct answer):** A standard ACL (matches source only) with a trailing 'deny any' blocks all other traffic too, including VLAN20.


## NET-026 — NAT (High)

**Symptom:** Internal PCs cannot browse the internet even though the ISP link is up.

**Expected Fault (correct answer):** NAT is defined (access-list + pool) but not actually applied to the inside/outside interfaces.


## NET-027 — NAT (Medium)

**Symptom:** NAT overload is applied but PCs still cannot reach the internet.

**Expected Fault (correct answer):** ACL 1 used by the NAT statement denies the source network instead of permitting it.


## NET-028 — NAT (Medium)

**Symptom:** Server1 needs to be reachable from the internet on port 80, but external users get connection refused.

**Expected Fault (correct answer):** Static NAT (port-forward) entry for Server1's port 80 was never configured on R1.


## NET-029 — Wireless (Medium)

**Symptom:** Laptop cannot see the lab Wi-Fi SSID 'NetSage-Lab' at all.

**Expected Fault (correct answer):** SSID broadcast is disabled on the access point, so the network is hidden.


## NET-030 — Wireless (Low)

**Symptom:** Laptop sees the SSID and connects, but has no IP address and no internet.

**Expected Fault (correct answer):** Wrong WPA2 passphrase entered on the laptop, so it never fully associates to pull a DHCP lease.

