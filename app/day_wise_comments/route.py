from datetime import date
from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session
from app.database import get_db

from app.day_wise_comments.schemas import CommentCreate
from app.day_wise_comments.controller import CommentInstance
from app.models import DayWiseComment

Comment = APIRouter(prefix="/comments", tags=["Day Wise Comment"])

# ===============================
# 🔹 ADD COMMENT
# ===============================
@Comment.post("/comments/add", status_code=status.HTTP_201_CREATED)
def add_comment(
    request: CommentCreate,
    db: Session = Depends(get_db)
):
    return CommentInstance.add_comment(request, db)


# ===============================
# 🔹 GET COMMENTS (DAY-WISE)
# ===============================
@Comment.get("/comments/{user_id}/{organization_id}/{day}", status_code=status.HTTP_200_OK)
def get_comments_daywise(
    user_id: int,
    organization_id: int,
    day: int,
    date: date,
    db: Session = Depends(get_db)
):
    return CommentInstance.get_comments_daywise(
        user_id, organization_id, day, date, db
    )


