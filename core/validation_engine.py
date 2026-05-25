import json

class ValidationEngine:

    def __init__(self):
        self.confirmed = []

    def validate(self, attack_results: list) -> list:
        for result in attack_results:
            if result['status_code'] is None:
                continue
            if result['blocked']:
                continue

            finding = {
                'url': result['url'],
                'method': result.get('method', 'GET'),
                'status_code': result['status_code'],
                'test_type': result.get('test_type', 'UNKNOWN'),
                'injected_value': result.get('injected_value', ''),
                'confirmed': False,
                'reason': ''
            }

            if result['status_code'] == 200:
                body = result.get('body', '') or ''

                # Check if injected value appears in response body
                if result.get('injected_value') and result['injected_value'] in body:
                    finding['confirmed'] = True
                    finding['reason'] = f"Response contains injected value: {result['injected_value']}"

                # Check if body has meaningful content
                elif len(body) > 50:
                    finding['confirmed'] = True
                    finding['reason'] = 'Endpoint returned data without authentication'

            if finding['confirmed']:
                self.confirmed.append(finding)

        return self.confirmed
