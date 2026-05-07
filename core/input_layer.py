"""
APEX Input Layer
Reads OpenAPI/Swagger specifications and extracts API endpoint metadata.
"""

import json
import yaml
from pathlib import Path
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin


class APISpec:
    """Represents a parsed API specification."""
    
    def __init__(self, title: str, version: str, base_url: str):
        self.title = title
        self.version = version
        self.base_url = base_url
        self.endpoints: List[Endpoint] = []
    
    def __repr__(self):
        return f"APISpec('{self.title}', {len(self.endpoints)} endpoints)"


class Endpoint:
    """Represents a single API endpoint."""
    
    def __init__(
        self,
        path: str,
        method: str,
        summary: str = "",
        description: str = "",
        parameters: List[Dict] = None,
        request_body: Dict = None,
        responses: Dict = None,
        security: List[Dict] = None,
        tags: List[str] = None
    ):
        self.path = path
        self.method = method.upper()
        self.summary = summary
        self.description = description
        self.parameters = parameters or []
        self.request_body = request_body or {}
        self.responses = responses or {}
        self.security = security or []
        self.tags = tags or []
    
    @property
    def requires_auth(self) -> bool:
        """Check if this endpoint requires authentication."""
        return len(self.security) > 0
    
    @property
    def has_path_params(self) -> bool:
        """Check if URL contains path parameters like {id}."""
        return "{" in self.path and "}" in self.path
    
    def __repr__(self):
        auth_flag = " [AUTH]" if self.requires_auth else ""
        return f"Endpoint('{self.method} {self.path}'{auth_flag})"


class InputLayer:
    """
    Reads and parses OpenAPI 3.0+ specifications from URLs or files.
    Extracts structured endpoint data for downstream analysis.
    """
    
    def __init__(self):
        self.spec: Optional[APISpec] = None
    
    def load_from_url(self, url: str) -> APISpec:
        """Fetch and parse spec from a URL."""
        import requests
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        content_type = response.headers.get('content-type', '')
        
        if 'yaml' in content_type or url.endswith(('.yaml', '.yml')):
            raw_spec = yaml.safe_load(response.text)
        else:
            raw_spec = response.json()
        
        return self._parse_spec(raw_spec, base_url=self._extract_base_url(raw_spec, url))
    
    def load_from_file(self, filepath: str) -> APISpec:
        """Load and parse spec from a local file."""
        path = Path(filepath)
        content = path.read_text()
        
        if path.suffix in ('.yaml', '.yml'):
            raw_spec = yaml.safe_load(content)
        else:
            raw_spec = json.loads(content)
        
        return self._parse_spec(raw_spec, base_url=self._extract_base_url(raw_spec, ""))
    
    def _extract_base_url(self, raw_spec: Dict, fallback_url: str) -> str:
        """Extract base URL from spec or construct from fallback."""
        servers = raw_spec.get('servers', [])
        if servers:
            return servers[0].get('url', fallback_url)
        
        if fallback_url:
            return fallback_url.rsplit('/', 1)[0] + '/'
        
        return "http://localhost:5000/"
    
    def _parse_spec(self, raw_spec: Dict, base_url: str) -> APISpec:
        """Parse raw spec into structured APISpec object."""
        info = raw_spec.get('info', {})
        
        self.spec = APISpec(
            title=info.get('title', 'Unknown API'),
            version=info.get('version', 'unknown'),
            base_url=base_url
        )
        
        paths = raw_spec.get('paths', {})
        global_security = raw_spec.get('security', [])
        
        for path, methods in paths.items():
            for method, details in methods.items():
                if method in ('parameters', 'summary', 'description'):
                    continue
                
                endpoint = self._parse_endpoint(
                    path=path,
                    method=method,
                    details=details,
                    global_security=global_security
                )
                self.spec.endpoints.append(endpoint)
        
        return self.spec
    
    def _parse_endpoint(
        self,
        path: str,
        method: str,
        details: Dict,
        global_security: List[Dict]
    ) -> Endpoint:
        """Parse individual endpoint details."""
        security = details.get('security', global_security)
        
        if security is None:
            security = []
        
        return Endpoint(
            path=path,
            method=method,
            summary=details.get('summary', ''),
            description=details.get('description', ''),
            parameters=details.get('parameters', []),
            request_body=details.get('requestBody', {}),
            responses=details.get('responses', {}),
            security=security,
            tags=details.get('tags', [])
        )
    
    def get_endpoints(self) -> List[Endpoint]:
        """Return all parsed endpoints."""
        if not self.spec:
            raise RuntimeError("No spec loaded. Call load_from_url() or load_from_file() first.")
        return self.spec.endpoints
    
    def get_endpoints_by_method(self, method: str) -> List[Endpoint]:
        """Filter endpoints by HTTP method."""
        return [e for e in self.get_endpoints() if e.method == method.upper()]
    
    def get_authenticated_endpoints(self) -> List[Endpoint]:
        """Return only endpoints requiring authentication."""
        return [e for e in self.get_endpoints() if e.requires_auth]
    
    def get_public_endpoints(self) -> List[Endpoint]:
        """Return only endpoints NOT requiring authentication."""
        return [e for e in self.get_endpoints() if not e.requires_auth]
    
    def get_endpoints_with_path_params(self) -> List[Endpoint]:
        """Return endpoints with path parameters (BOLA candidates)."""
        return [e for e in self.get_endpoints() if e.has_path_params]


# --- Standalone execution for testing ---
if __name__ == "__main__":
    print("=" * 60)
    print("APEX Input Layer - VAmPI Spec Parser")
    print("=" * 60)
    
    input_layer = InputLayer()
    
    spec_url = "http://localhost:5000/openapi.json"
    print(f"\n[1] Fetching spec from: {spec_url}")
    
    try:
        api_spec = input_layer.load_from_url(spec_url)
    except Exception as e:
        print(f"ERROR: Failed to load spec: {e}")
        local_path = Path.home() / "vampi_spec.json"
        if local_path.exists():
            print(f"\n[1b] Falling back to local file: {local_path}")
            api_spec = input_layer.load_from_file(str(local_path))
        else:
            raise
    
    print(f"\n[2] API Title: {api_spec.title}")
    print(f"    Version: {api_spec.version}")
    print(f"    Base URL: {api_spec.base_url}")
    print(f"    Total Endpoints: {len(api_spec.endpoints)}")
    
    print("\n" + "=" * 60)
    print("[3] ALL ENDPOINTS:")
    print("=" * 60)
    for ep in api_spec.endpoints:
        auth = "🔒" if ep.requires_auth else "🔓"
        params = " [params]" if ep.has_path_params else ""
        print(f"  {auth} {ep.method:6} {ep.path:25} {params}")
    
    print("\n" + "=" * 60)
    print("[4] BOLA CANDIDATES (path parameters):")
    print("=" * 60)
    bola_targets = input_layer.get_endpoints_with_path_params()
    for ep in bola_targets:
        print(f"  {ep.method:6} {ep.path}")
        if ep.parameters:
            for param in ep.parameters:
                print(f"    └─ param: {param.get('name')} (in: {param.get('in')})")
    
    print("\n" + "=" * 60)
    print("[5] AUTHENTICATION REQUIRED:")
    print("=" * 60)
    auth_required = input_layer.get_authenticated_endpoints()
    for ep in auth_required:
        print(f"  {ep.method:6} {ep.path}")
    
    print("\n" + "=" * 60)
    print("[6] PUBLIC ENDPOINTS (no auth):")
    print("=" * 60)
    public = input_layer.get_public_endpoints()
    for ep in public:
        print(f"  {ep.method:6} {ep.path}")
    
    print("\n" + "=" * 60)
    print("Analysis complete.")
    print("=" * 60)
