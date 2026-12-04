# APEX — Automated API Security Testing Framework

A modular, pipeline-driven API security testing framework that simulates real-world penetration testing workflows. APEX automatically maps API attack surfaces, identifies vulnerabilities using rule-based heuristics, and constructs multi-step exploit chains with structured remediation reporting.

## Problem Statement

Modern applications rely heavily on APIs, but existing security tools detect vulnerabilities in isolation and fail to demonstrate how multiple weaknesses combine into real-world attack scenarios. APEX addresses this by correlating findings into chained attack paths that show actual system compromise potential.

## Features

- API endpoint reconnaissance and attack surface mapping
- Rule-based heuristic vulnerability detection (BOLA, sensitive path exposure, information disclosure)
- Risk-based prioritization and scoring
- Agent-driven decision layer that orders test execution, testing destructive endpoints last
- Scope enforcement and rate limiting via a dedicated Control Layer
- BOLA (Broken Object Level Authorization) testing via payload injection
- Validation engine that confirms real vulnerabilities and removes false positives
- Multi-step attack chain construction linking information disclosure to privilege escalation
- Structured JSON security report with severity ratings and remediation guidance

## Architecture

```
OpenAPI Spec
     |
Input Layer          — Parses Swagger/OpenAPI specification
     |
Recon Engine         — Probes endpoints, records live response data
     |
Analysis Engine      — Applies heuristic rules to flag vulnerabilities
     |
Priority Engine      — Scores and ranks findings by risk level
     |
Agent Decision Layer — Orders test execution, destructive tests last
     |
Control Layer        — Enforces scope whitelist and rate limiting
     |
Attack Engine        — Generates and sends targeted payloads
     |
Validation Engine    — Confirms real vulnerabilities, removes false positives
     |
Chaining Engine      — Correlates findings into multi-step attack paths
     |
Reporting Engine     — Produces structured report with remediation guidance
```

## Current Testing

APEX was tested against VAmPI, a deliberately vulnerable API application, deployed inside Docker within an isolated Host-Only VM network.

The framework identified:

- Publicly accessible endpoints without authentication
- Sensitive and debug endpoints exposing internal data
- BOLA candidates via path parameter analysis
- Destructive operations with no authentication required
- 11 multi-step attack chains linking information disclosure to unauthorized data access

## Sample Output

```
--- RANKED FINDINGS ---
[40] GET /createdb        [PUBLIC_200, SENSITIVE_PATH:createdb]
[40] GET /users/v1/_debug [PUBLIC_200, SENSITIVE_PATH:debug]
[30] GET /users/v1/{username} [PUBLIC_200, BOLA_CANDIDATE]

--- ATTACK CHAINS ---
CHAIN_6 [CRITICAL]
  Step 1: Information Disclosure  GET /users/v1/_debug
  Step 2: BOLA Exploitation       GET /users/v1/{username}
  Impact: Full unauthorized data access via chained exploitation

CHAIN_11 [CRITICAL]
  Step 1: Destructive Operation   GET /createdb
  Impact: Complete data destruction — no authentication required

--- APEX SECURITY ASSESSMENT REPORT ---
Findings  : 12
Critical  : 2
High      : 5
Low       : 5
Chains    : 11
```

## Tech Stack

- Python 3.10
- Docker
- Ubuntu 22.04 VM (Host-Only isolated network)
- VAmPI (deliberately vulnerable target API)
- Libraries: requests, pyyaml, pydantic, sqlite-utils, rich

## Project Structure

```
apex/
├── configs/
├── core/
│   ├── input_layer.py
│   ├── recon_engine.py
│   ├── analysis_engine.py
│   ├── priority_engine.py
│   ├── agent.py
│   ├── control_layer.py
│   ├── attack_engine.py
│   ├── validation_engine.py
│   ├── chaining_engine.py
│   ├── reporting_engine.py
│   └── config_loader.py
├── docs/
├── reports/
├── screenshots/
├── tests/
├── main.py
├── test_recon.py
└── requirements.txt
```

## Setup

```bash
git clone https://github.com/Rakshi1709/APEX-api-security-framework
cd APEX-api-security-framework
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 test_recon.py
```

## Ethical Notice

This framework is designed exclusively for authorized security testing. All development and testing was conducted in an isolated Host-Only VM environment against a deliberately vulnerable target (VAmPI). Never use this against systems you do not own or have explicit written authorization to test.

## Author

Rakshitha — Computer Science Engineering Student, Chennai, India
Aspiring SOC Analyst with secondary interest in VAPT/Penetration Testing
