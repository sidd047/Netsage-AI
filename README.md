# NetSage AI — Automated Network Diagnostic Platform

A troubleshooting assistant for Cisco-style lab networks. It combines a
**deterministic rule checker** with an **AI diagnostic model**, and every
diagnosis must be **approved, edited, or rejected by a human** before it
counts as "deployed."

## Project Structure

```
netsage-ai/
├── data/
│   ├── generate_cases.py     # builds cases.csv (run once)
│   └── cases.csv             # 30 lab cases (VLAN, Gateway, DHCP, DNS, Routing, ACL, NAT, Wireless)
├── prompts/
│   └── diagnose_prompt.md    # system prompt, forces strict JSON output
├── src/
│   ├── checker.py            # deterministic rule engine (regex-based)
│   ├── engine.py             # orchestrator: checker first, AI second
│   └── app.py                # Streamlit dashboard (HITL gate)
├── docs/
│   └── model_audit_log.md    # auto-updated review log
├── system_config.json        # model name, thresholds
└── requirements.txt
```

## How It Works

1. Operator opens the dashboard and picks a case (e.g. NET-001).
2. `checker.py` runs regex/rule checks on the raw `show` command output.
3. **If** the checker finds a known pattern (interface down, missing VLAN,
   DHCP pool missing, etc.) → that becomes the diagnosis directly. No AI
   call, no hallucination risk, instant answer.
4. **If not** → the case is sent to the AI model using the prompt in
   `prompts/diagnose_prompt.md`, which forces a strict JSON response
   (`root_cause`, `osi_layer`, `confidence`, `evidence`, `next_command`,
   `fix_steps`).
5. Either way, the result is shown to a human operator, who must click
   **Approve & Deploy**, **Edit Commands & Deploy**, or **Reject**.
6. Every decision is appended to `docs/model_audit_log.md`, which the
   Dashboard page turns into agreement-rate metrics and charts.

## Setup (local, Windows PowerShell)

```powershell
# 1. Go to the project folder
cd path\to\netsage-ai

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your Groq API key (free — see "Getting a free API key" below)
$env:GROQ_API_KEY = "your_key_here"

# 4. Run the dashboard (same terminal window, same session)
python -m streamlit run src\app.py
```

Without an API key the app still runs completely fine — cases where the
deterministic checker finds something (10 of the 30 cases) work exactly
the same. Cases needing the AI (20 of the 30) show a clearly labelled
"[MOCK MODE]" placeholder instead of a real diagnosis.

## Getting a free API key (Groq)

1. Go to https://console.groq.com and sign up (no credit card needed).
2. Sidebar → **API Keys** → **Create API Key**.
3. Copy the key (starts with `gsk_...`) — you only see it once.
4. Set it in your terminal **before** running Streamlit:
   ```powershell
   $env:GROQ_API_KEY = "gsk_your_key_here"
   ```
   This only lasts for that terminal session — if you close the terminal
   and open a new one, set it again before running the app.

## Deploying to Streamlit Community Cloud

1. Push this folder to a GitHub repo.
2. On https://share.streamlit.io, create a new app, point it at the repo,
   set **Main file path** to `src/app.py`.
3. In the app's **Settings → Secrets**, add:
   ```
   GROQ_API_KEY = "your_key_here"
   ```
4. Deploy. Your live URL will look like `https://<name>.streamlit.app`.

## Demo Script (for viva / evaluation)

1. Open Dashboard → show it's empty ("No cases reviewed yet").
2. Go to "Diagnose a case", pick **NET-001** (VLAN, sub-interface shutdown).
3. Click **Run Diagnostic** → point out it came from the 🟢 Rule Engine
   (fast, deterministic, evidence shown).
4. Click **Approve & Deploy**.
5. Pick a case that goes to the 🤖 AI Model path (e.g. NET-008) and repeat,
   this time try **Edit Commands** to show human override.
6. Pick one case and click **Reject** to show false-positive logging.
7. Go back to Dashboard → show the agreement rate, counts-by-issue-type
   chart, and the full audit log table — this is your "auditability"
   evidence for the report.

## Where to Extend

- Add more rules to `src/checker.py` for other misconfig patterns.
- Add more cases in `data/generate_cases.py`.
- `engine.py` already supports both Groq (free) and Anthropic Claude —
  just set the matching environment variable.
