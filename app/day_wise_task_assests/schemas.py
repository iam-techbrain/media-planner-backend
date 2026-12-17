from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime

class AprovalUpdate(BaseModel):
    
    status: int

class AssetsApproval(BaseModel):
    
    approval_status: int

class CommentCreate(BaseModel):
    organization_id: int
    user_id: int
    day: int
    date: date
    comment: str
    role: int   # 1 = client, 2 = admin

class CommentResponse(BaseModel):
    comment: str
    role: int
    time: datetime