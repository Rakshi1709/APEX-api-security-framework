import json
from datetime import datetime

class ReportingEngine:

    REMEDIATION = {
        'BOLA_CANDIDATE': 'Implement object-level authorization checks. Verify that the authenticated user owns the requested resource before returning data.',
        'SENSITIVE_PATH:debug': 'Disable or remove debug endpoints in production. Debug endpoints must never be publicly accessible.',
        'SENSITIVE_PATH:createdb': 'Remove or restrict database management endpoints. These operations must require admin authentication and should not be exposed via API.',
        'PUBLIC_200': 'Review all publicly accessible endpoints. Ensure sensitive operations require authentication.'
    }

    def __init__(self):
        self.report = {}

    def generate(self, ranked_findings: list, chains: list, confirmed: list) -> dict:
        self.report = {
            'title': 'APEX Security Assessment Report',
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'summary': {
                'total_findings': len(ranked_findings),
                'confirmed_vulnerabilities': len(confirmed),
                'attack_chains': len(chains),
                'critical': len([f for f in ranked_findings if f['risk_score'] >= 40]),
                'high': len([f for f in ranked_findings if 20 <= f['risk_score'] < 40]),
                'low': len([f for f in ranked_findings if f['risk_score'] < 20])
            },
            'findings': [],
            'attack_chains': chains
        }

        for finding in ranked_findings:
            severity = 'CRITICAL' if finding['risk_score'] >= 40 else \
                      'HIGH' if finding['risk_score'] >= 20 else 'LOW'

            remediation = 'Review and restrict access to this endpoint.'
            for flag in finding.get('flags', []):
                if flag in self.REMEDIATION:
                    remediation = self.REMEDIATION[flag]
                    break
                for key in self.REMEDIATION:
                    if flag.startswith(key):
                        remediation = self.REMEDIATION[key]
                        break

            self.report['findings'].append({
                'endpoint': f"{finding['method']} {finding['path']}",
                'severity': severity,
                'risk_score': finding['risk_score'],
                'flags': finding['flags'],
                'remediation': remediation
            })

        return self.report

    def save(self, filepath: str):
        with open(filepath, 'w') as f:
            json.dump(self.report, f, indent=4)
        print(f"Report saved to {filepath}")

    def print_summary(self):
        s = self.report['summary']
        print("\n" + "=" * 60)
        print("APEX SECURITY ASSESSMENT REPORT")
        print("=" * 60)
        print(f"Generated : {self.report['generated_at']}")
        print(f"Findings  : {s['total_findings']}")
        print(f"Critical  : {s['critical']}")
        print(f"High      : {s['high']}")
        print(f"Low       : {s['low']}")
        print(f"Chains    : {s['attack_chains']}")
        print("\n--- TOP FINDINGS ---")
        for f in self.report['findings'][:5]:
            print(f"\n  [{f['severity']}] {f['endpoint']}")
            print(f"  Risk Score  : {f['risk_score']}")
            print(f"  Flags       : {f['flags']}")
            print(f"  Remediation : {f['remediation']}")
        print("\n--- ATTACK CHAINS ---")
        for chain in self.report['attack_chains']:
            print(f"\n  {chain['chain_id']} [{chain['severity']}]")
            for step in chain['steps']:
                print(f"    Step {step['step']}: {step['action']} → {step['endpoint']}")
            print(f"    Impact: {chain['impact']}")
        print("=" * 60)
