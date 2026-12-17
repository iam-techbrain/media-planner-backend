from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime

class Clientrequest(BaseModel):
    organization_id: int
    user_id: int

    post_title: str
    post_description: Optional[str] = None

    no_of_posts: Optional[str] = None
    types_of_posts: Optional[str] = None
    content_caption: Optional[str] = None
    platform: Optional[str] = None

    day: Optional[str] = None
    date: date

class Clientrequestupdate(BaseModel):

    post_title: str
    post_description: str
    no_of_posts: str
    types_of_posts: str
    content_caption: str
    platform: str

