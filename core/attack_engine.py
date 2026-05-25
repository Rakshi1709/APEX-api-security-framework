import requests

class AttackEngine:

    BOLA_TEST_USERNAMES = ['user1', 'user2', 'admin', 'test']
    BOLA_TEST_IDS = ['1', '2', '3', '99']

    def __init__(self, config: dict, control_layer):
        self.base_url = config['base_url']
        self.timeout = config['timeout']
        self.control = control_layer

    def _send(self, method: str, url: str) -> dict:
        approval = self.control.approve(url)
        if not approval['approved']:
            return {'url': url, 'status_code': None, 'body': None, 'blocked': True, 'reason': approval['reason']}
        try:
            response = requests.request(method=method, url=url, timeout=self.timeout)
            return {
                'url': url,
                'status_code': response.status_code,
                'body': response.text[:500],
                'blocked': False,
                'reason': None
            }
        except Exception as e:
            return {'url': url, 'status_code': None, 'body': None, 'blocked': False, 'reason': str(e)}

    def test_bola(self, finding: dict) -> list:
        results = []
        path = finding['path']

        if '{username}' in path:
            for username in self.BOLA_TEST_USERNAMES:
                url = self.base_url + path.replace('{username}', username)
                result = self._send(finding['method'], url)
                result['test_type'] = 'BOLA'
                result['injected_value'] = username
                results.append(result)

        if '{book_title}' in path:
            for title in ['book1', 'book2', 'admin_book']:
                url = self.base_url + path.replace('{book_title}', title)
                result = self._send(finding['method'], url)
                result['test_type'] = 'BOLA'
                result['injected_value'] = title
                results.append(result)

        return results

    def run(self, queue: list) -> list:
        all_results = []
        for finding in queue:
            if 'BOLA_CANDIDATE' in finding.get('flags', []):
                results = self.test_bola(finding)
                all_results.extend(results)
        return all_results
