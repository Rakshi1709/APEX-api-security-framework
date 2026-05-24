class AnalysisEngine:

    SENSITIVE_PATHS = ['debug', 'admin', 'createdb', 'config', 'test', 'backup', 'internal']

    def __init__(self):
        self.findings = []

    def analyse(self, recon_results: list) -> list:
        for result in recon_results:
            if not result['reachable']:
                continue

            flags = []

            # Rule 1: Public endpoint returning 200
            if result['status_code'] == 200:
                flags.append('PUBLIC_200')

            # Rule 2: Sensitive path keyword
            for keyword in self.SENSITIVE_PATHS:
                if keyword in result['path'].lower():
                    flags.append(f'SENSITIVE_PATH:{keyword}')

            # Rule 3: Path parameter present (BOLA candidate)
            if '{' in result['path']:
                flags.append('BOLA_CANDIDATE')

            if flags:
                self.findings.append({
                    'path': result['path'],
                    'method': result['method'],
                    'status_code': result['status_code'],
                    'flags': flags
                })

        return self.findings
