class AgentDecisionLayer:

    DESTRUCTIVE_KEYWORDS = ['createdb', 'delete', 'reset', 'wipe', 'drop']

    def __init__(self):
        self.tested = []
        self.queue = []

    def is_destructive(self, finding: dict) -> bool:
        path = finding['path'].lower()
        method = finding['method'].upper()
        if method == 'DELETE':
            return True
        for keyword in self.DESTRUCTIVE_KEYWORDS:
            if keyword in path:
                return True
        return False

    def build_queue(self, ranked_findings: list) -> list:
        safe = [f for f in ranked_findings if not self.is_destructive(f)]
        destructive = [f for f in ranked_findings if self.is_destructive(f)]
        self.queue = safe + destructive
        return self.queue

    def next_target(self) -> dict:
        for finding in self.queue:
            key = f"{finding['method']}:{finding['path']}"
            if key not in self.tested:
                return finding
        return None

    def mark_tested(self, finding: dict):
        key = f"{finding['method']}:{finding['path']}"
        self.tested.append(key)
