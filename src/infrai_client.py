import os
import time
from typing import Any

import requests


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: dict[str, Any], status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    """Small REST client shared by logs and the account control plane."""

    def __init__(self, key: str | None = None, base_url: str = "https://api.infrai.cc"):
        self.key = key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def call(self, method: str, path: str, *, params: dict[str, str] | None = None,
             payload: dict[str, Any] | None = None) -> dict[str, Any]:
        for attempt in range(4):
            response = requests.request(
                method=method,
                url=f"{self.base_url}{path}",
                params=params,
                json=payload,
                headers={"Authorization": f"Bearer {self.key}"},
                timeout=30,
            )
            envelope = response.json()
            if not envelope.get("ok"):
                error = envelope.get("error") or {}
                raise InfraiError(error.get("code", "INFRAI_ERROR"), error, response.status_code)
            if response.status_code == 429 and attempt < 3:
                retry_after = response.headers.get("Retry-After")
                time.sleep(float(retry_after) if retry_after else 2 ** attempt)
                continue
            if response.status_code >= 500:
                raise requests.HTTPError(f"Infrai transport status {response.status_code}")
            return envelope.get("data") or {}
        raise requests.HTTPError("Infrai request retry budget exhausted")

    def ingest_logs(self, entries: list[dict[str, Any]], idempotency_key: str) -> dict[str, Any]:
        # Infrai capability: logs.ingest
        return self.call("POST", "/v1/logs/ingest", payload={"entries": entries, "idempotency_key": idempotency_key})

    def search_logs(self, query: str) -> dict[str, Any]:
        return self.call("GET", "/v1/logs/search", params={"q": query})

    def list_keys(self) -> dict[str, Any]:
        return self.call("GET", "/v1/account/keys/list")
