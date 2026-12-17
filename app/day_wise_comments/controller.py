from asyncio import tasks
from datetime import date
from urllib import request
from sqlalchemy.orm import Session
from app import models
from app.models import DayWiseComment
from sqlalchemy.orm import joinedload



class CommentController:

# ===============================
# 🔹 ADD COMMENT Function
# ===============================

    def add_comment(self, request, db: Session):
    
        new_comment = DayWiseComment(
            organization_id=request.organization_id,
            user_id=request.user_id,
            day=request.day,
            date=request.date,
            comment=request.comment,
            role=request.role   # 1 = client, 2 = admin
        )

        db.add(new_comment)
        db.commit()
        db.refresh(new_comment)

        return {
            "status": True,
            "message": "Comment added successfully"
        }
    
# ===============================
# 🔹 Fetch COMMENT Function
# ===============================
    
    def get_comments_daywise(self, user_id, organization_id, day, date, db: Session):
            
        comments = db.query(DayWiseComment)\
            .filter(
                DayWiseComment.user_id == user_id,
                DayWiseComment.organization_id == organization_id,
                DayWiseComment.day == day,
                DayWiseComment.date == date
            )\
            .order_by(DayWiseComment.created_at.asc())\
            .all()
        # print(comments);
        # 🔥 IMPORTANT: empty case handle
        if not comments:
            return {
                "status": True,
                "data": []
            }

        return {
            "status": True,
            "data": [
                {
                    "id": c.id,
                    "comment": c.comment,
                    "role": c.role,
                    "time": c.created_at,
                    "day": c.day,
                    "date": c.date,
                    "auth_id": c.auth_id,
                    "auth_name": c.auth_user.name if c.auth_user else None
                }
                for c in comments
            ]
        }

# 🔥 instance
CommentInstance = CommentController()