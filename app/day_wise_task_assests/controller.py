from asyncio import tasks
from datetime import date
import tempfile
from urllib import request
import zipfile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app import models
from app.day_wise_task_assests.schemas import AssetsApproval
from app.models import DayWiseComment, DayWiseTaskAssests
from sqlalchemy.orm import joinedload
# import base64
from fastapi import UploadFile, HTTPException
import shutil
import os
from uuid import uuid4



class AssetsController:

    # ==========================
    # 🔹 CREATE Assests Comment
    # ==========================
     # 🔥 THIS METHOD MUST BE INSIDE CLASS
     
    def save_file(self, file: UploadFile, file_type: str):
            try:
                # 🔥 pointer reset
                file.file.seek(0)

                # 🔥 folder decide
                if file_type.lower() in ["image", "jpg", "jpeg", "png", "webp"]:
                    folder = "images"
                else:
                    folder = "documents"

                UPLOAD_DIR = "uploads"
                upload_path = os.path.join(UPLOAD_DIR, folder)

                # create folder
                os.makedirs(upload_path, exist_ok=True)

                # 🔥 safe filename
                if file.filename:
                    ext = file.filename.split(".")[-1]
                else:
                    ext = "bin"

                unique_name = f"{uuid4().hex}.{ext}"
                file_path = os.path.join(upload_path, unique_name)

                # save file
                with open(file_path, "wb") as buffer:
                    shutil.copyfileobj(file.file, buffer)

                # return URL
                return f"/uploads/{folder}/{unique_name}"

            except Exception as e:
                print("SAVE FILE ERROR:", str(e))
                raise e


    async def create_task_assets(
                self,
                organization_id,
                user_id,
                day,
                file_type,
                file,
                date,
                db
            ):
        try:
            # 🔥 correct call (self use karo)
            file_url = self.save_file(file, file_type)

            new_asset = DayWiseTaskAssests(
                organization_id=organization_id,
                user_id=user_id,
                day=day,
                date=date,
                file_type=file_type,
                file=file_url
            )

            db.add(new_asset)
            db.commit()
            db.refresh(new_asset)

            return {
                "message": "Asset uploaded successfully",
                "data": {
                    "id": new_asset.id,
                    "file_type": new_asset.file_type,
                    "file_url": new_asset.file
                }
            }

        except Exception as e:
            print("ERROR:", str(e))
            return {"error": str(e)}
            


    # ==========================
    # 🔹 GET ALL
    # ==========================
    def get_all_tasks_assets(self, db: Session):

        assets = db.query(DayWiseTaskAssests)\
            .options(
                joinedload(DayWiseTaskAssests.user),
                joinedload(DayWiseTaskAssests.organization)
            ).all()

        return {
            "message": "All assets fetched successfully",
            "count": len(assets),
            "data": [
                {
                    "id": asset.id,
                    "organization_id": asset.organization_id,
                    "organization_name": asset.organization.organization_name if asset.organization else None,
                    "user_id": asset.user_id,
                    "user_name": asset.user.name if asset.user else None,
                    "file_type": asset.file_type,
                    "file": asset.file,
                    "day": asset.day,
                    "status": asset.status,
                    "approval_status": asset.approval_status, 
                    "created_at": asset.created_at,
                    "updated_at": asset.updated_at
                }
                for asset in assets
            ]
        }


    # ==========================
    # 🔹 GET BY USER + ORG
    # ==========================
    def get_task_assets_by_user_and_organization(
        self, user_id: int, organization_id: int, db: Session
    ):

        assets = db.query(DayWiseTaskAssests)\
            .options(
                joinedload(DayWiseTaskAssests.user),
                joinedload(DayWiseTaskAssests.organization)
            )\
            .filter(
                DayWiseTaskAssests.user_id == user_id,
                DayWiseTaskAssests.organization_id == organization_id,
                # DayWiseTaskAssests.date == date
            ).all()

        if not assets:
            raise HTTPException(status_code=404, detail="Assets not found")

        return {
            "message": "Assets fetched successfully",
            "count": len(assets),
            "data": [
                {
                    "id": asset.id,
                    "organization_id": asset.organization_id,
                    "organization_name": asset.organization.organization_name if asset.organization else None,
                    "user_id": asset.user_id,
                    "user_name": asset.user.name if asset.user else None,
                    "file_type": asset.file_type,
                    "file": asset.file,
                    "day": asset.day,
                    # "date": asset.date,
                    "status": asset.status,
                    "approval_status": asset.approval_status,
                    "created_at": asset.created_at,
                    "updated_at": asset.updated_at
                }
                for asset in assets
            ]
        }


    # ==========================
    # 🔹 DELETE ASSET
    # ==========================
    # def delete_task_asset(self, asset_id: int, db: Session):

    #     asset = db.query(DayWiseTaskAssests).filter(
    #         DayWiseTaskAssests.id == asset_id
    #     ).first()

    #     if not asset:
    #         raise HTTPException(status_code=404, detail="Asset not found")

    #     db.delete(asset)
    #     db.commit()

    #     return {
    #         "success": True,
    #         "message": "Asset deleted successfully"
    #     }


    def delete_task_asset(self, asset_id: int, db: Session):
    
        # 🔍 1. Find asset
        asset = db.query(DayWiseTaskAssests).filter(
            DayWiseTaskAssests.id == asset_id
        ).first()

        if not asset:
            raise HTTPException(status_code=404, detail="Asset not found")

        # 🔥 2. FILE DELETE LOGIC
        if asset.file:

            # Example stored path: /uploads/images/abc.jpg
            file_path = asset.file

            # Remove starting slash
            file_path = file_path.lstrip("/")

            # Absolute path (important for server)
            absolute_path = os.path.join(os.getcwd(), file_path)

            if os.path.exists(absolute_path):
                os.remove(absolute_path)
            else:
                print(f"File not found: {absolute_path}")

        # 🔥 3. DB DELETE
        db.delete(asset)
        db.commit()

        return {
            "success": True,
            "message": "Asset + file deleted successfully"
        }

    

    # ===============================
    # 🔹 Aproval REQUEST update
    # ===============================
    def update_aproval(self, user_id, organization_id, day, request, db: Session):
        
        task = db.query(DayWiseTaskAssests).filter(
            DayWiseTaskAssests.user_id == user_id,
            DayWiseTaskAssests.organization_id == organization_id,
            DayWiseTaskAssests.day == day
        ).first()

        # ✅ Correct check
        if not task:
            return {
                "success": False,
                "message": "Task not found",
                "data": None
            }

        # ✅ Update status
        task.status = request.status

        db.commit()
        db.refresh(task)

        return {
            "success": True,
            "message": "Approval updated successfully",
            "data": {
                "id": task.id,
                "status": task.status
            }
        }
    


    # ==========================
    # 🔹 Day wise Status
    # ==========================
    def get_status_daywise(
        self, user_id: int, organization_id: int, day: int, date: date, db: Session
    ):

        assets = db.query(DayWiseTaskAssests)\
            .options(
                joinedload(DayWiseTaskAssests.user),
                joinedload(DayWiseTaskAssests.organization)
            )\
            .filter(
                DayWiseTaskAssests.user_id == user_id,
                DayWiseTaskAssests.organization_id == organization_id,
                DayWiseTaskAssests.day == day,
                DayWiseTaskAssests.date == date
            ).all()

        # ❌ REMOVE THIS
        # if not assets:
        #     raise HTTPException(status_code=404, detail="Assets not found")

        # ✅ RETURN EMPTY LIST
        return [
            {
                "organization_id": asset.organization_id,
                "organization_name": asset.organization.organization_name if asset.organization else None,
                "user_id": asset.user_id,
                "user_name": asset.user.name if asset.user else None,
                "status": asset.status,
                "day": asset.day,
                "date": asset.date
            }
            for asset in assets
        ]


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
    
    def get_comments_daywise(self, user_id, organization_id, day, db: Session):
    
        comments = db.query(DayWiseComment)\
            .filter(
                DayWiseComment.user_id == user_id,
                DayWiseComment.organization_id == organization_id,
                DayWiseComment.day == day,
            )\
            .order_by(DayWiseComment.created_at.asc())\
            .all()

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
                    "day": c.day
                }
                for c in comments
            ]
        }
    
    def download_file(self, filename: str):
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))

        file_path = os.path.join(BASE_DIR, "..", "..", "uploads", "images", filename)
        file_path = os.path.abspath(file_path)

        print("DOWNLOAD PATH:", file_path)  # 🔍 debug

        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")

        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="application/octet-stream"
        )
    

    def download_zip(self, user_id: int, organization_id: int, day: int, db):
        # 🔹 DB se images fetch
        assets = db.query(DayWiseTaskAssests).filter(
            DayWiseTaskAssests.user_id == user_id,
            DayWiseTaskAssests.organization_id == organization_id,
            DayWiseTaskAssests.day == day,
            DayWiseTaskAssests.file_type == "image"
        ).all()

        if not assets:
            raise HTTPException(status_code=404, detail="No images found")

        # 🔹 temp zip file
        temp_zip = tempfile.NamedTemporaryFile(delete=False, suffix=".zip")

        with zipfile.ZipFile(temp_zip.name, "w") as zipf:

            for asset in assets:
                if not asset.file:
                    continue

                # "/uploads/images/abc.png"
                file_path = asset.file.lstrip("/")
                absolute_path = os.path.join(os.getcwd(), file_path)

                if os.path.exists(absolute_path):
                    zipf.write(
                        absolute_path,
                        os.path.basename(absolute_path)
                    )
                else:
                    print("❌ Missing:", absolute_path)

        return FileResponse(
            path=temp_zip.name,
            filename=f"images_day_{day}.zip",
            media_type="application/zip"
        )
    

    def update_image_approval(self, id: int, request: AssetsApproval, db: Session):
    
        task = db.query(DayWiseTaskAssests).filter(
            DayWiseTaskAssests.id == id
        ).first()

        if not task:
            return {
                "success": False,
                "message": "Image not found",
                "data": None
            }

        task.approval_status = request.approval_status

        db.commit()
        db.refresh(task)

        return {
            "success": True,
            "message": "Image updated successfully",
            "data": {
                "id": task.id,
                "approval_status": task.approval_status
            }
        }
# 🔥 instance
AssestsInstance = AssetsController()