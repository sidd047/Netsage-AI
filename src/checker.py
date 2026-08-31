"""
checker.py
----------
Deterministic rule engine. Runs BEFORE the AI is asked anything.

A lot of network faults are 100% mechanically detectable from raw `show`
command text using simple regex/string checks - no need to "ask an AI"
for those and risk a wrong/creative answer. We only fall back to the LLM
(see engine.py) when these deterministic checks find nothing.
"""
import re
from collections import Counter


def check_admin_down(text):
    m = re.search(r"(\S+)\s+is administratively down", text)
    if m:
        return {
            "rule": "interface_administratively_down",
            "evidence": m.group(0),
            "next_command": f"no shutdown (on {m.group(1)})",
            "confidence": 0.97,
        }
    return None


def check_missing_vlan(text):
    if "show vlan brief" in text.lower() and re.search(r"vlan\s*\d+.*missing", text, re.I):
        return {
            "rule": "vlan_missing_from_database",
            "evidence": text.strip().splitlines()[-1],
            "next_command": "show vlan brief",
            "confidence": 0.9,
        }
    return None


def check_dhcp_pool_missing(text):
    if re.search(r"pool\s+\S+\s+not found", text, re.I) or "no ip dhcp pool" in text.lower():
        return {
            "rule": "dhcp_pool_missing",
            "evidence": text.strip(),
            "next_command": "show ip dhcp pool",
            "confidence": 0.9,
        }
    return None


def check_gateway_subnet_mismatch(text):
    ip_m = re.search(r"IP:\s*([\d.]+)\s+Mask:\s*([\d.]+)\s+Gateway:\s*([\d.]+)", text)
    if ip_m:
        ip, mask, gw = ip_m.groups()
        if not _same_subnet(ip, gw, mask):
            return {
                "rule": "gateway_wrong_subnet",
                "evidence": ip_m.group(0),
                "next_command": "ipconfig",
                "confidence": 0.95,
            }
    return None


def check_no_gateway(text):
    if "Gateway: 0.0.0.0" in text:
        return {
            "rule": "no_default_gateway_configured",
            "evidence": "Gateway: 0.0.0.0",
            "next_command": "ipconfig",
            "confidence": 0.95,
        }
    return None


def check_acl_deny_all_source(text):
    if re.search(r"deny\s+ip\s+\S+\s+\S+\s+any", text) or re.search(r"deny\s+\d", text):
        return {
            "rule": "acl_blocks_source_network",
            "evidence": text.strip().splitlines()[-2] if len(text.strip().splitlines()) > 1 else text.strip(),
            "next_command": "show access-lists",
            "confidence": 0.85,
        }
    return None


def check_nat_not_applied(text):
    if "no 'ip nat inside'" in text or "not applied" in text.lower():
        return {
            "rule": "nat_not_applied_to_interfaces",
            "evidence": text.strip(),
            "next_command": "show ip nat statistics",
            "confidence": 0.9,
        }
    return None


def check_mtu_mismatch(text):
    mtus = re.findall(r"MTU\s+(\d+)", text)
    if len(mtus) >= 2 and len(set(mtus)) > 1:
        return {
            "rule": "ospf_mtu_mismatch",
            "evidence": f"MTU values found: {mtus}",
            "next_command": "show ip ospf interface brief",
            "confidence": 0.9,
        }
    return None


CHECKS = [
    check_admin_down,
    check_no_gateway,
    check_gateway_subnet_mismatch,
    check_missing_vlan,
    check_dhcp_pool_missing,
    check_mtu_mismatch,
    check_nat_not_applied,
    check_acl_deny_all_source,
]


def _same_subnet(ip, gw, mask):
    def to_int(a):
        parts = [int(x) for x in a.split(".")]
        return (parts[0] << 24) + (parts[1] << 16) + (parts[2] << 8) + parts[3]
    ip_i, gw_i, mask_i = to_int(ip), to_int(gw), to_int(mask)
    return (ip_i & mask_i) == (gw_i & mask_i)


def run_all_checks(show_outputs: str):
    """
    Main entry point used by engine.py.
    Returns dict: {"status": "ERRORS_DETECTED" | "NO_DETERMINISTIC_MATCH",
                    "findings": [ ... ]}
    """
    findings = []
    for check in CHECKS:
        try:
            result = check(show_outputs)
        except Exception:
            result = None
        if result:
            findings.append(result)

    status = "ERRORS_DETECTED" if findings else "NO_DETERMINISTIC_MATCH"
    return {"status": status, "findings": findings}


if __name__ == "__main__":
    sample = "GigabitEthernet0/0.30 is administratively down, line protocol is down"
    print(run_all_checks(sample))
