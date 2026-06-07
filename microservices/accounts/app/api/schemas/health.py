from datetime import datetime

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    database: str
    jwt: str
    events: str
    timestamp: datetime

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "status": "ok",
                    "database": "ok",
                    "jwt": "ok",
                    "events": "enabled",
                    "timestamp": "2026-05-30T10:15:30Z",
                }
            ]
        }
    }
