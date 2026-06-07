from __future__ import annotations

from app.infrastructure.adapters.blue_plug_adapter import BluePlugAdapter
from app.infrastructure.adapters.green_plug_adapter import GreenPlugAdapter
from app.infrastructure.adapters.red_plug_adapter import RedPlugAdapter

_ADAPTERS = {
    "redPlug": RedPlugAdapter,
    "greenPlug": GreenPlugAdapter,
    "bluePlug": BluePlugAdapter,
}


def get_adapter(endpoint_name: str) -> RedPlugAdapter | GreenPlugAdapter | BluePlugAdapter:
    """Return the correct adapter for the given provider slug.

    endpoint_name must be one of: redPlug, greenPlug, bluePlug.
    This value is stored in api_info.endpoint_name when the provider is seeded.
    """
    cls = _ADAPTERS.get(endpoint_name)
    if cls is None:
        raise ValueError(f"No adapter for provider '{endpoint_name}'. Expected one of: {list(_ADAPTERS)}")
    return cls()
