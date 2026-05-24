import requests
from typing import List, Dict

class ReconEngine:
    
    def __init__(self, config: dict):
        self.base_url = config['base_url']
        self.timeout = config['timeout']
        self.results = []
    
    def probe_endpoint(self, endpoint: dict) -> dict:
        url = self.base_url + endpoint['path']
        method = endpoint['method'].upper()
        
        try:
            response = requests.request(
                method=method,
                url=url,
                timeout=self.timeout
            )
            return {
                'path': endpoint['path'],
                'method': method,
                'status_code': response.status_code,
                'response_time': response.elapsed.total_seconds(),
                'body_length': len(response.text),
                'reachable': True
            }
        except requests.exceptions.ConnectionError:
            return {
                'path': endpoint['path'],
                'method': method,
                'status_code': None,
                'response_time': None,
                'body_length': None,
                'reachable': False
            }
    
    def run(self, endpoints: List[dict]) -> List[dict]:
        for endpoint in endpoints:
            result = self.probe_endpoint(endpoint)
            self.results.append(result)
        return self.results
