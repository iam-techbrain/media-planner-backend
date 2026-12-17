from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    name: str
    role: int
    organization_name: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str