import time

class ControlLayer:

    def __init__(self, config: dict):
        self.allowed_hosts = config.get('allowed_hosts', ['localhost'])
        self.rate_limit = config.get('rate_limit', 1.0)
        self.dry_run = config.get('dry_run', False)
        self._last_request_time = 0

    def is_allowed(self, url: str) -> bool:
        for host in self.allowed_hosts:
            if host in url:
                return True
        return False

    def enforce_rate_limit(self):
        now = time.time()
        elapsed = now - self._last_request_time
        if elapsed < self.rate_limit:
            time.sleep(self.rate_limit - elapsed)
        self._last_request_time = time.time()

    def approve(self, url: str) -> dict:
        if not self.is_allowed(url):
            return {'approved': False, 'reason': f'URL not in allowed scope: {url}'}
        if self.dry_run:
            return {'approved': False, 'reason': 'dry_run mode enabled'}
        self.enforce_rate_limit()
        return {'approved': True, 'reason': 'passed all checks'}
