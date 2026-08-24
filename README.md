# APEX – API Security Testing Framework

APEX is an automated API security testing framework designed to discover, analyze, prioritize, test, validate, and report API security weaknesses.

## Features

- API endpoint reconnaissance
- Security finding analysis
- Risk-based prioritization
- BOLA testing
- Validation of suspected vulnerabilities
- Attack-chain generation
- Scope enforcement and rate limiting
- Automated security reporting

## Architecture

Input → Recon → Analysis → Priority → Agent Decision → Control → Attack → Validation → Chaining → Reporting

## Current Testing

APEX was tested against VAmPI, a deliberately vulnerable API application.

The framework identified:
- Publicly accessible endpoints
- Sensitive/debug endpoints
- BOLA candidates
- Destructive operations
- Multi-step attack chains

## Project Structure

```text
apex/
├── configs/
├── core/
├── docs/
├── reports/
├── screenshots/
├── tests/
├── main.py
├── test_recon.py
└── requirements.txt
