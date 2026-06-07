from pydantic import BaseModel


class HealthResponse(BaseModel):
    gateway: str
    accounts: str
    catalog: str
    reservation: str
    integration: str
    analytics_billing: str
