class ChainingEngine:

    def __init__(self):
        self.chains = []

    def build_chains(self, ranked_findings: list, confirmed: list) -> list:

        # Rule 1: Debug/info disclosure + BOLA candidate = attack chain
        info_endpoints = [
            f for f in ranked_findings
            if any('SENSITIVE_PATH' in flag for flag in f.get('flags', []))
        ]
        bola_endpoints = [
            f for f in ranked_findings
            if 'BOLA_CANDIDATE' in f.get('flags', [])
        ]

        for info in info_endpoints:
            for bola in bola_endpoints:
                chain = {
                    'chain_id': f"CHAIN_{len(self.chains)+1}",
                    'steps': [
                        {
                            'step': 1,
                            'action': 'Information Disclosure',
                            'endpoint': f"{info['method']} {info['path']}",
                            'purpose': 'Extract usernames or sensitive data'
                        },
                        {
                            'step': 2,
                            'action': 'BOLA Exploitation',
                            'endpoint': f"{bola['method']} {bola['path']}",
                            'purpose': 'Use discovered data to access unauthorized resources'
                        }
                    ],
                    'impact': 'Full unauthorized data access via chained exploitation',
                    'severity': 'CRITICAL' if info['risk_score'] >= 40 else 'HIGH'
                }
                self.chains.append(chain)

        # Rule 2: Public destructive endpoint = standalone critical chain
        destructive = [
            f for f in ranked_findings
            if any('createdb' in flag or 'SENSITIVE_PATH:createdb' in flag
                   for flag in f.get('flags', []))
        ]
        for d in destructive:
            chain = {
                'chain_id': f"CHAIN_{len(self.chains)+1}",
                'steps': [
                    {
                        'step': 1,
                        'action': 'Destructive Operation',
                        'endpoint': f"{d['method']} {d['path']}",
                        'purpose': 'Wipe database without authentication'
                    }
                ],
                'impact': 'Complete data destruction — no authentication required',
                'severity': 'CRITICAL'
            }
            self.chains.append(chain)

        return self.chains
