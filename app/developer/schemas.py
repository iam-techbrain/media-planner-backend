from typing import Any, Dict
from pydantic import BaseModel


class DeveloperLogin(BaseModel):
    email: str
    password: str


class DeveloperRecordPayload(BaseModel):
    data: Dict[str, Any]
