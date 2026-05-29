from core.config_loader import load_config
from core.input_layer import InputLayer
from core.analysis_engine import AnalysisEngine
from core.priority_engine import PriorityEngine
from core.agent import AgentDecisionLayer
from core.control_layer import ControlLayer
from core.attack_engine import AttackEngine
import yaml

config = load_config()

input_layer = InputLayer()
with open("configs/vampi_spec.yaml") as f:
    raw_spec = yaml.safe_load(f)
api_spec = input_layer._parse_spec(raw_spec, base_url="http://localhost:5000")

endpoints = [
    {'path': ep.path, 'method': ep.method, 'auth_required': ep.requires_auth}
    for ep in api_spec.endpoints
]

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

agent = AgentDecisionLayer()
queue = agent.build_queue(ranked)

control = ControlLayer(config)
attack = AttackEngine(config, control)
attack_results = attack.run(queue)

print("\n--- ATTACK RESULTS ---")
for r in attack_results:
    if r['blocked']:
        print(f"BLOCKED: {r['url']} ({r['reason']})")
    else:
        print(f"[{r['status_code']}] {r['url']} (injected: {r['injected_value']})")

from core.validation_engine import ValidationEngine

validator = ValidationEngine()
confirmed = validator.validate(attack_results)

print("\n--- CONFIRMED VULNERABILITIES ---")
if confirmed:
    for v in confirmed:
        print(f"[CONFIRMED] {v['url']} - {v['reason']}")
else:
    print("No confirmed vulnerabilities (VAmPI not responding live)")

from core.chaining_engine import ChainingEngine

chainer = ChainingEngine()
chains = chainer.build_chains(ranked, confirmed)

print("\n--- ATTACK CHAINS ---")
for chain in chains:
    print(f"\n{chain['chain_id']} [{chain['severity']}]")
    for step in chain['steps']:
        print(f"  Step {step['step']}: {step['action']}")
        print(f"    Endpoint : {step['endpoint']}")
        print(f"    Purpose  : {step['purpose']}")
    print(f"  Impact: {chain['impact']}")

from core.reporting_engine import ReportingEngine

reporter = ReportingEngine()
report = reporter.generate(ranked, chains, confirmed)
reporter.print_summary()
reporter.save("reports/apex_report.json")
