from datetime import date
from http.client import HTTPException
import os

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
# from app.day_wise_task_assests import schemas
from app.day_wise_task_assests.schemas import AprovalUpdate, AssetsApproval, CommentCreate
from app.day_wise_task_assests.controller import AssestsInstance
from app.models import DayWiseComment

TaskAssests = APIRouter(prefix="/taskassests", tags=["Task Assests"])

@TaskAssests.post("/upload")
async def create_task_assets(
    organization_id: int = Form(...),
    user_id: int = Form(...),
    day: int = Form(None),
    date: date = Form(None),

    file_type: str = Form(...),   # ✅ string
    file: UploadFile = File(...), # ✅ actual file

    db: Session = Depends(get_db)
):
    return await AssestsInstance.create_task_assets(
        organization_id,
        user_id,
        day,
        file_type,
        file,
        date,
        db
    )



@TaskAssests.get("/", status_code=status.HTTP_200_OK)
def get_all_tasks_assets(db: Session = Depends(get_db)):
    return AssestsInstance.get_all_tasks_assets(db)


@TaskAssests.get("/tasks/{user_id}/{organization_id}", status_code=status.HTTP_200_OK)
def get_task_assets_by_user_and_organization(
    user_id: int,
    organization_id: int,
    db: Session = Depends(get_db)
):
    return AssestsInstance.get_task_assets_by_user_and_organization(
        user_id, organization_id, db
    )

@TaskAssests.delete("/delete/{asset_id}", status_code=status.HTTP_200_OK)
def delete_task_asset(
    asset_id: int,
    db: Session = Depends(get_db)
):
    return AssestsInstance.delete_task_asset(asset_id, db)


@TaskAssests.put("/update/requestapproval/{user_id}/{organization_id}/{day}")
async def update_task(
    user_id: int,
    organization_id: int,
    day: int,
    request: AprovalUpdate,
    db: Session = Depends(get_db)
):
    return AssestsInstance.update_aproval(
        user_id, organization_id, day, request, db
    )


@TaskAssests.get("/daywisestatus/{user_id}/{organization_id}/{day}", status_code=status.HTTP_200_OK)
def get_status_daywise(
    user_id: int,
    organization_id: int,
    day: int,
    date: date,
    db: Session = Depends(get_db)
):
    return AssestsInstance.get_status_daywise(
        user_id, organization_id,day, date, db
    )

# ===============================
# 🔹 ADD COMMENT
# ===============================
@TaskAssests.post("/comments/add", status_code=status.HTTP_201_CREATED)
def add_comment(
    request: CommentCreate,
    db: Session = Depends(get_db)
):
    return AssestsInstance.add_comment(request, db)


# ===============================
# 🔹 GET COMMENTS (DAY-WISE)
# ===============================
@TaskAssests.get("/comments/{user_id}/{organization_id}/{day}", status_code=status.HTTP_200_OK)
def get_comments_daywise(
    user_id: int,
    organization_id: int,
    day: int,
    db: Session = Depends(get_db)
):
    return AssestsInstance.get_comments_daywise(
        user_id, organization_id, day, db
    )


@TaskAssests.get("/download/{filename}")
def download_image(filename: str):
    return AssestsInstance.download_file(filename)

@TaskAssests.get("/download-zip/{user_id}/{organization_id}/{day}")
def download_zip(
    user_id: int,
    organization_id: int,
    day: int,
    db: Session = Depends(get_db)
):
    return AssestsInstance.download_zip(user_id, organization_id, day, db)

@TaskAssests.put("/update/image-approval/{id}")
async def update_image_approval(
    id: int,
    request: AssetsApproval,
    db: Session = Depends(get_db)
):
    return AssestsInstance.update_image_approval(id, request, db)
