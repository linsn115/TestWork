from dataclasses import dataclass


@dataclass(slots=True)
class IntegrationRequest:
    method: str
    endpoint: str
    payload: dict | None = None
    headers: dict | None = None


class BaseIntegrationClient:
    async def send(self, request: IntegrationRequest) -> dict:
        return {
            "status": "NOT_IMPLEMENTED",
            "endpoint": request.endpoint,
            "method": request.method,
        }
