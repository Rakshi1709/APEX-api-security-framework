"""
APEX Input Layer
Reads OpenAPI/Swagger specifications and extracts API endpoint metadata.
"""

import json
import requests
from typing import List, Dict, Optional


class APISpec:
    """Represents parsed API specification."""

    def __init__(self, title: str, version: str, base_url: str):
        self.title = title
        self.version = version
        self.base_url = base_url
        self.endpoints: List[Endpoint] = []


class Endpoint:
    """Represents a single API endpoint."""

    def __init__(
        self,
        path: str,
        method: str,
        summary: str = "",
        parameters: List[Dict] = None,
        security: List[Dict] = None
    ):
        self.path = path
        self.method = method.upper()
        self.summary = summary
        self.parameters = parameters or []
        self.security = security or []

    @property
    def requires_auth(self) -> bool:
        return len(self.security) > 0

    @property
    def has_path_params(self) -> bool:
        return "{" in self.path and "}" in self.path


class InputLayer:
    """
    Loads and parses OpenAPI specifications.
    """

    def __init__(self):
        self.spec: Optional[APISpec] = None

    def load_from_url(self, url: str) -> APISpec:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        raw_spec = response.json()
        return self._parse_spec(raw_spec, base_url="http://localhost:5000")

    def _parse_spec(self, raw_spec: Dict, base_url: str) -> APISpec:
        info = raw_spec.get("info", {})

        self.spec = APISpec(
            title=info.get("title", "Unknown API"),
            version=info.get("version", "unknown"),
            base_url=base_url
        )

        paths = raw_spec.get("paths", {})
        global_security = raw_spec.get("security", [])

        for path, methods in paths.items():
            for method, details in methods.items():
                if method in ("parameters", "summary", "description"):
                    continue

                security = details.get("security", global_security)

                if security is None:
                    security = []

                endpoint = Endpoint(
                    path=path,
                    method=method,
                    summary=details.get("summary", ""),
                    parameters=details.get("parameters", []),
                    security=security
                )

                self.spec.endpoints.append(endpoint)

        return self.spec

    def get_endpoints(self) -> List[Endpoint]:
        if not self.spec:
            raise RuntimeError("No spec loaded.")
        return self.spec.endpoints

    def get_endpoints_with_path_params(self) -> List[Endpoint]:
        return [e for e in self.get_endpoints() if e.has_path_params]

    def get_authenticated_endpoints(self) -> List[Endpoint]:
        return [e for e in self.get_endpoints() if e.requires_auth]

    def get_public_endpoints(self) -> List[Endpoint]:
        return [e for e in self.get_endpoints() if not e.requires_auth]


if __name__ == "__main__":
    print("=" * 60)
    print("APEX Input Layer - VAmPI Spec Parser")
    print("=" * 60)

    input_layer = InputLayer()

    spec_url = "http://localhost:5000/openapi.json"
    print(f"\n[1] Fetching spec from: {spec_url}")

    api_spec = input_layer.load_from_url(spec_url)

    print(f"\n[2] API Title: {api_spec.title}")
    print(f"    Version: {api_spec.version}")
    print(f"    Base URL: {api_spec.base_url}")
    print(f"    Total Endpoints: {len(api_spec.endpoints)}")

    print("\n" + "=" * 60)
    print("[3] ALL ENDPOINTS:")
    print("=" * 60)

    for ep in api_spec.endpoints:
        auth = "🔒" if ep.requires_auth else "🔓"
        params = "[params]" if ep.has_path_params else ""
        print(f" {auth} {ep.method:6} {ep.path:25} {params}")

    print("\n" + "=" * 60)
    print("[4] BOLA CANDIDATES")
    print("=" * 60)

    for ep in input_layer.get_endpoints_with_path_params():
        print(f" {ep.method:6} {ep.path}")

    print("\nAnalysis complete.")
    print("=" * 60)
