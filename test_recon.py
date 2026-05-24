from core.input_layer import InputLayer
from core.analysis_engine import AnalysisEngine
from core.priority_engine import PriorityEngine
import yaml

# Load spec from local file
input_layer = InputLayer()
with open("configs/vampi_spec.yaml") as f:
    raw_spec = yaml.safe_load(f)
api_spec = input_layer._parse_spec(raw_spec, base_url="http://localhost:5000")

# Build mock recon results from spec (no live probing needed)
results = []
for ep in api_spec.endpoints:
    results.append({
        'path': ep.path,
        'method': ep.method,
        'status_code': 200 if not ep.requires_auth else 401,
        'response_time': 0.1,
        'body_length': 100,
        'reachable': True
    })

analyser = AnalysisEngine()
findings = analyser.analyse(results)

priority = PriorityEngine()
ranked = priority.score(findings)

print("\n--- RANKED FINDINGS ---")
for f in ranked:
    print(f"[{f['risk_score']}] {f['method']} {f['path']} {f['flags']}")

from core.agent import AgentDecisionLayer

agent = AgentDecisionLayer()
queue = agent.build_queue(ranked)

print("\n--- AGENT EXECUTION ORDER ---")
for i, target in enumerate(queue):
    destructive = "DESTRUCTIVE" if agent.is_destructive(target) else "safe"
    print(f"{i+1}. [{target['risk_score']}] {target['method']} {target['path']} ({destructive})")
