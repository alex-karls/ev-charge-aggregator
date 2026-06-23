from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class EndpointParameter:
    param_id: int
    endpoint_id: int
    param_name: str
    param_type: str
    required: bool


@dataclass
class ProviderEndpoint:
    """A registered provider API endpoint (api_info + its parameters).

    endpoint_name is the provider slug: "redPlug" | "greenPlug" | "bluePlug".
    api_base_url is the shared server root: https://davinci.softlab.ntua.gr/saas26
    """

    endpoint_id: int
    api_key: str
    api_base_url: str
    endpoint_name: str
    provider_id: str
    parameters: list[EndpointParameter] = field(default_factory=list)

    @property
    def base(self) -> str:
        return self.api_base_url.rstrip("/")
