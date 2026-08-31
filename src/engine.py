"""
engine.py
---------
Orchestrator: for a given case ->
  1. Run the deterministic checker (checker.py).
  2. If it found something -> package that as the diagnosis directly
     (fast, free, 100% explainable, no LLM call needed).
  3. If it found nothing -> build the prompt from prompts/diagnose_prompt.md,
     call the AI model, and parse its JSON response into the same shape.

Supports two AI providers, checked in this order:
  1. GROQ_API_KEY  (free, no credit card - recommended for students)
  2. ANTHROPIC_API_KEY (Claude, paid)
If neither is set, runs in MOCK MODE so the rest of the app still works.
"""
import json
import os
import re
from pathlib import Path

from src import checker

BASE_DIR = Path(__file__).resolve().parent.parent
PROMPT_PATH = BASE_DIR / "prompts" / "diagnose_prompt.md"
CONFIG_PATH = BASE_DIR / "system_config.json"


def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)


def build_prompt(case: dict) -> str:
    template = PROMPT_PATH.read_text(encoding="utf-8")
    prompt = template.replace("{{symptom}}", case["symptom"])
    prompt = prompt.replace("{{topology_note}}", case["topology_note"])
    prompt = prompt.replace("{{show_outputs}}", case["show_outputs"])
    return prompt


def _extract_json(text: str) -> dict:
    """AI models sometimes wrap JSON in ```json fences even when told not
    to - strip those defensively before parsing."""
    cleaned = re.sub(r"```json|```", "", text).strip()
    return json.loads(cleaned)


def _fallback_parse_error(text: str) -> dict:
    return {
        "root_cause": "AI response could not be parsed as JSON.",
        "osi_layer": "Unknown",
        "confidence": 0.0,
        "evidence": text[:300],
        "next_command": "N/A",
        "fix_steps": [],
    }


def call_llm(prompt: str, config: dict) -> dict:
    """
    Calls the AI model configured for diagnosis.

    - Groq (free, no credit card) - set GROQ_API_KEY. Uses Llama models.
    - Anthropic Claude - set ANTHROPIC_API_KEY. Used if GROQ_API_KEY is absent.

    If neither key is available, falls back to a clearly-labelled MOCK
    response so the rest of the pipeline (dashboard, audit log, demo)
    still works during development / offline demos.
    """
    groq_key = os.environ.get("GROQ_API_KEY")
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY")

    if groq_key:
        return _call_groq(prompt, config, groq_key)
    if anthropic_key:
        return _call_anthropic(prompt, config, anthropic_key)

    return {
        "root_cause": "[MOCK MODE - no API key set] Unable to reach AI model.",
        "osi_layer": "Unknown",
        "confidence": 0.0,
        "evidence": "No API key configured - this is a placeholder response for offline demo/testing.",
        "next_command": "show running-config",
        "fix_steps": ["Set GROQ_API_KEY (free, recommended) or ANTHROPIC_API_KEY to enable real AI diagnosis."],
    }


def _call_groq(prompt: str, config: dict, api_key: str) -> dict:
    from groq import Groq
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=config.get("groq_model", "llama-3.3-70b-versatile"),
        max_tokens=config.get("max_tokens", 1000),
        messages=[{"role": "user", "content": prompt}],
    )
    text = response.choices[0].message.content
    try:
        return _extract_json(text)
    except json.JSONDecodeError:
        return _fallback_parse_error(text)


def _call_anthropic(prompt: str, config: dict, api_key: str) -> dict:
    import anthropic
    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model=config.get("model", "claude-sonnet-4-6"),
        max_tokens=config.get("max_tokens", 1000),
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(block.text for block in response.content if block.type == "text")
    try:
        return _extract_json(text)
    except json.JSONDecodeError:
        return _fallback_parse_error(text)


def diagnose_case(case: dict) -> dict:
    """
    Main entry point used by app.py.
    Returns a dict with: source ("rule_engine" | "ai_model"), status,
    and the structured diagnosis fields.
    """
    config = load_config()
    check_result = checker.run_all_checks(case["show_outputs"])

    if check_result["status"] == "ERRORS_DETECTED":
        top = check_result["findings"][0]
        diagnosis = {
            "root_cause": f"Deterministic rule '{top['rule']}' matched.",
            "osi_layer": _infer_layer(top["rule"]),
            "confidence": top["confidence"],
            "evidence": top["evidence"],
            "next_command": top["next_command"],
            "fix_steps": _fix_steps_for_rule(top["rule"]),
        }
        return {"source": "rule_engine", "status": "ERRORS_DETECTED", **diagnosis}

    prompt = build_prompt(case)
    diagnosis = call_llm(prompt, config)
    return {"source": "ai_model", "status": "NO_DETERMINISTIC_MATCH", **diagnosis}


def _infer_layer(rule: str) -> str:
    mapping = {
        "interface_administratively_down": "Data Link",
        "no_default_gateway_configured": "Network",
        "gateway_wrong_subnet": "Network",
        "vlan_missing_from_database": "Data Link",
        "dhcp_pool_missing": "Network",
        "ospf_mtu_mismatch": "Network",
        "nat_not_applied_to_interfaces": "Network",
        "acl_blocks_source_network": "Network",
    }
    return mapping.get(rule, "Unknown")


def _fix_steps_for_rule(rule: str):
    steps = {
        "interface_administratively_down": ["configure terminal", "interface <name>", "no shutdown", "end"],
        "no_default_gateway_configured": ["Open PC IP configuration", "Set default gateway to the correct SVI/router IP"],
        "gateway_wrong_subnet": ["Open PC IP configuration", "Correct the gateway IP so it is in the same subnet as the PC"],
        "vlan_missing_from_database": ["configure terminal", "vlan <id>", "name <vlan-name>", "end"],
        "dhcp_pool_missing": ["configure terminal", "ip dhcp pool <name>", "network <subnet> <mask>", "default-router <gateway>", "end"],
        "ospf_mtu_mismatch": ["configure terminal", "interface <link>", "ip mtu <matching-value>", "end"],
        "nat_not_applied_to_interfaces": ["configure terminal", "interface <inside-if>", "ip nat inside", "interface <outside-if>", "ip nat outside", "end"],
        "acl_blocks_source_network": ["show access-lists", "Edit/remove the deny line blocking the required source network"],
    }
    return steps.get(rule, ["Review configuration manually."])
