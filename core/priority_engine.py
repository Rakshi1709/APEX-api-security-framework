class PriorityEngine:

    FLAG_SCORES = {
        'PUBLIC_200': 10,
        'BOLA_CANDIDATE': 20,
    }

    def __init__(self):
        self.ranked = []

    def score(self, findings: list) -> list:
        for finding in findings:
            total_score = 0

            for flag in finding['flags']:
                # Check exact match first
                if flag in self.FLAG_SCORES:
                    total_score += self.FLAG_SCORES[flag]
                # Check prefix match for SENSITIVE_PATH:keyword
                elif flag.startswith('SENSITIVE_PATH:'):
                    total_score += 30

            self.ranked.append({
                'path': finding['path'],
                'method': finding['method'],
                'status_code': finding['status_code'],
                'flags': finding['flags'],
                'risk_score': total_score
            })

        # Sort highest score first
        self.ranked.sort(key=lambda x: x['risk_score'], reverse=True)
        return self.ranked
