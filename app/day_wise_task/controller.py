from asyncio import tasks
# from turtle import pd
from urllib import request
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app import models
from app.day_wise_task import schemas
from app.models import DayWiseTask, User
from sqlalchemy.orm import joinedload
import pandas as pd



class ClientController:

    # ==========================
    # 🔹 CREATE CLIENT REQUEST
    # ==========================
    def create_client_request(self, request, db: Session):

        new_task = DayWiseTask(
            organization_id=request.organization_id,
            user_id=request.user_id,

            post_title=request.post_title,
            post_description=request.post_description,

            no_of_posts=request.no_of_posts,
            types_of_posts=request.types_of_posts,
            content_caption=request.content_caption,
            platform=request.platform,

            day=request.day,
            date=request.date
        )

        db.add(new_task)
        db.commit()
        db.refresh(new_task)

        return {
            "success" : True, #shubham changed here
            "message": "Task created successfully",
            "data": new_task
        }
    

    # ==========================
    # 🔹 upload Excel CLIENT REQUEST
    # ==========================
    # @staticmethod
    # async def create_client_request_upload_excel(user_id, organization_id, file, db):

    #     try:
    #         filename = file.filename.lower()

    #         # ✅ File read
    #         if filename.endswith(".csv"):
    #             df = pd.read_csv(file.file)
    #         elif filename.endswith(".xlsx") or filename.endswith(".xls"):
    #             df = pd.read_excel(file.file, engine="openpyxl")
    #         else:
    #             raise HTTPException(400, "Unsupported file format")

    #         if df.empty:
    #             raise HTTPException(400, "File is empty")

    #         # 🔥 MAGIC LINE → sab NaN ko None bana dega
    #         df = df.where(pd.notnull(df), None)

    #         tasks_list = []

    #         for _, row in df.iterrows():

    #             new_task = DayWiseTask(
    #                 organization_id=organization_id,
    #                 user_id=user_id,
    #                 post_title=row.get("post_title"),
    #                 post_description=row.get("post_description"),
    #                 no_of_posts=row.get("no_of_posts"),
    #                 types_of_posts=row.get("types_of_posts"),
    #                 content_caption=row.get("content_caption"),
    #                 platform=row.get("platform"),
    #                 day=row.get("day"),
    #                 date=pd.to_datetime(row.get("date")).date() if row.get("date") else None,
    #                 status=1
    #             )

    #             tasks_list.append(new_task)

    #         db.bulk_save_objects(tasks_list)
    #         db.commit()

    #         return {
    #             "message": f"{len(tasks_list)} records uploaded successfully"
    #         }

    #     except Exception as e:
    #         print("ERROR:", e)
    #         raise HTTPException(status_code=500, detail=str(e))


    # @staticmethod
    # async def create_client_request_upload_excel(user_id, organization_id, file, db):

    #     try:
    #         filename = file.filename.lower()

    #         # ✅ File read
    #         if filename.endswith(".csv"):
    #             df = pd.read_csv(file.file)
    #         elif filename.endswith(".xlsx") or filename.endswith(".xls"):
    #             df = pd.read_excel(file.file, engine="openpyxl")
    #         else:
    #             raise HTTPException(400, "Unsupported file format")

    #         if df.empty:
    #             raise HTTPException(400, "File is empty")
    #         df = df.where(pd.notnull(df), None)
    #         tasks_list = []
    #         skipped_rows = 0

    #         for _, row in df.iterrows():

    #             post_title = row.get("post_title")

    #             # 🔥 FINAL FIX (NaN + empty + spaces)
    #             if pd.isna(post_title) or str(post_title).strip() == "":
    #                 skipped_rows += 1
    #                 continue

    #             new_task = DayWiseTask(
    #                 organization_id=organization_id,
    #                 user_id=user_id,
    #                 post_title=str(post_title).strip(),
    #                 post_description=row.get("post_description") or None,
    #                 no_of_posts=row.get("no_of_posts") or 1,
    #                 types_of_posts=row.get("types_of_posts") or None,
    #                 content_caption=row.get("content_caption") or None,
    #                 platform=row.get("platform") or None,
    #                 day=row.get("day"),
    #                 date = pd.to_datetime(row.get("date"), dayfirst=True).date() if row.get("date") else None,
    #                 status=1
    #             )

    #             tasks_list.append(new_task)
    #             print(row.to_dict())
    #         if tasks_list:
    #             db.bulk_save_objects(tasks_list)
    #             db.commit()

    #         return {
    #             "message": f"{len(tasks_list)} records uploaded successfully",
    #             "skipped_rows": skipped_rows
    #         }

    #     except Exception as e:
    #         print("ERROR:", e)
    #         raise HTTPException(status_code=500, detail=str(e))

    @staticmethod
    async def create_client_request_upload_excel(user_id, organization_id, file, db):

        try:
            filename = file.filename.lower()

            # ✅ File read
            if filename.endswith(".csv"):
                df = pd.read_csv(file.file)
            elif filename.endswith(".xlsx") or filename.endswith(".xls"):
                df = pd.read_excel(file.file, engine="openpyxl")
            else:
                raise HTTPException(400, "Unsupported file format")

            if df.empty:
                raise HTTPException(400, "File is empty")

            # ✅ NaN → None
            df = df.where(pd.notnull(df), None)

            tasks_list = []
            skipped_rows = 0

            for _, row in df.iterrows():

                post_title = row.get("post_title")

                # ✅ skip empty title
                if pd.isna(post_title) or str(post_title).strip().lower() == "nan" or str(post_title).strip() == "":
                    skipped_rows += 1
                    continue

                # ✅ date parse safe
                date_value = row.get("date")
                date = None
                if date_value:
                    try:
                        date = pd.to_datetime(date_value, dayfirst=True).date()
                    except:
                        date = None

                # ✅ DUPLICATE CHECK
                existing = db.query(DayWiseTask).filter(
                    DayWiseTask.post_title == str(post_title).strip(),
                    DayWiseTask.date == date,
                    DayWiseTask.user_id == user_id,
                    DayWiseTask.organization_id == organization_id
                ).first()

                if existing:
                    skipped_rows += 1
                    continue

                # ✅ FORCE CLEAN (NaN safe)
                def clean(val):
                    return None if pd.isna(val) else val

                new_task = DayWiseTask(
                    organization_id=organization_id,
                    user_id=user_id,
                    post_title=str(post_title).strip(),
                    post_description=clean(row.get("post_description")),
                    no_of_posts=clean(row.get("no_of_posts")) or 1,
                    types_of_posts=clean(row.get("types_of_posts")),
                    content_caption=clean(row.get("content_caption")),
                    platform=clean(row.get("platform")),
                    day=clean(row.get("day")),
                    date=date,
                    status=1
                )

                tasks_list.append(new_task)

            if tasks_list:
                db.bulk_save_objects(tasks_list)
                db.commit()

            return {
                "message": f"{len(tasks_list)} records uploaded successfully",
                "skipped_rows": skipped_rows
            }

        except Exception as e:
            print("ERROR:", e)
            raise HTTPException(status_code=500, detail=str(e))



    # ==============================
    # 🔹CLIENT REQUEST Get All Data
    # ==============================

    # def create_client_request_getallData(self, db: Session):

    #     tasks = db.query(DayWiseTask).all()

    #     return {
    #         "message": "All tasks fetched successfully",
    #         "data": tasks
    #     }

    def create_client_request_getallData(self, db: Session):

        tasks = db.query(DayWiseTask).all()

        return {
            "message": "All tasks fetched successfully",
            "data": [
                {
                    "id": task.id,
                    "organization_id": task.organization_id,
                    "user_id": task.user_id,
                    "post_title": task.post_title,
                    "post_description": task.post_description,
                    "no_of_posts": task.no_of_posts,
                    "types_of_posts": task.types_of_posts,
                    "content_caption": task.content_caption,
                    "platform": task.platform,
                    "day": task.day,
                    "date": task.date,
                    "status": task.status,
                    "created_at": task.created_at,
                    "updated_at": task.updated_at
                }
                for task in tasks
            ]
        }
    
    # ===========================
    # 🔹CLIENT REQUEST Get By ID
    # ============================
    
    def get_task_by_id(self, id: int, db: Session):

        task = db.query(DayWiseTask).filter(DayWiseTask.id == id).first()

        if not task:
            raise HTTPException(status_code=404, detail="Task not found")

        return {
            "success" : True, #shubham changed here
            "message": "Task fetched successfully",
            "data": task
        }
    
    # =======================================================
    # 🔹 CREATE CLIENT Filter Get User ID and Organization ID
    # ========================================================
    
    # first value ka liye
    # def get_task_by_user_and_organization(self, user_id: int, organization_id: int, db: Session):

    #     task = db.query(DayWiseTask)\
    #         .options(
    #             joinedload(DayWiseTask.user),           # 🔥 user join
    #             joinedload(DayWiseTask.organization)   # 🔥 org join
    #         )\
    #         .filter(
    #             DayWiseTask.user_id == user_id,
    #             DayWiseTask.organization_id == organization_id
    #         ).first()

    #     if not task:
    #         raise HTTPException(status_code=404, detail="Task not found")

    #     return {
    #         "message": "Task fetched successfully",
    #         "data": {
    #             "organization_id": task.organization_id,
    #             "user_id": task.user_id,
    #             "post_title": task.post_title,
    #             "post_description": task.post_description,
    #             "no_of_posts": task.no_of_posts,
    #             "types_of_posts": task.types_of_posts,
    #             "content_caption": task.content_caption,
    #             "platform": task.platform,
    #             "day": task.day,
    #             "date": task.date,
    #             "status": task.status,
    #             "user_name": task.user.name,
    #             "organization_name": task.organization.organization_name
    #         }
    #     }


    # Multiple values ke liye

    def get_task_by_user_and_organization(self, user_id: int, organization_id: int,  db: Session):

        tasks = db.query(DayWiseTask)\
            .options(
                joinedload(DayWiseTask.user),
                joinedload(DayWiseTask.organization)
            )\
            .filter(
                DayWiseTask.user_id == user_id,
                DayWiseTask.organization_id == organization_id
            ).order_by(DayWiseTask.date.asc(), DayWiseTask.id.asc())\
            .all()

        # shubham changed here
        if not tasks:
            return {
                "status": True,
                "data": []
            }

        return {
            'status' : True,
            "message": "Tasks fetched successfully",
            "data": [
                {
                    "id": task.id,
                    "organization_id": task.organization_id,
                    "user_id": task.user_id,
                    "post_title": task.post_title,
                    "post_description": task.post_description,
                    "no_of_posts": task.no_of_posts,
                    "types_of_posts": task.types_of_posts,
                    "content_caption": task.content_caption,
                    "platform": task.platform,
                    "day": task.day,
                    "date": task.date,
                    "status": task.status,
                    "user_name": task.user.name if task.user else None,
                    "organization_name": task.organization.organization_name if task.organization else None
                }
                for task in tasks
            ]
        }
    

    # ===============================
    # 🔹 CREATE CLIENT REQUEST update
    # ===============================
    def update_task_by_user_org_day(self, user_id, organization_id, day, request, db: Session):

        task = db.query(DayWiseTask).filter(
            DayWiseTask.user_id == user_id,
            DayWiseTask.organization_id == organization_id,
            DayWiseTask.day == day
        ).first()

         # shubham changed here
        if not tasks:
            return {
                "status": True,
                "data": []
            }

        # 🔥 Direct update (simple)
        task.post_title = request.post_title
        task.post_description = request.post_description
        task.no_of_posts = request.no_of_posts
        task.types_of_posts = request.types_of_posts
        task.content_caption = request.content_caption
        task.platform = request.platform
        task.day = request.day
        task.date = request.date

        db.commit()
        db.refresh(task)

        return {
            "success" : True,
            "message": "Task updated successfully",
            "data": task
        }
    

    @staticmethod
    def update_task_by_id(task_id, request, db):
        task = db.query(DayWiseTask).filter(
            DayWiseTask.id == task_id
        ).first()

        if not task:
            raise HTTPException(status_code=404, detail="Task not found")

        task.post_title = request.post_title
        task.post_description = request.post_description
        task.no_of_posts = request.no_of_posts
        task.types_of_posts = request.types_of_posts
        task.platform = request.platform

        db.commit()
        db.refresh(task)

        return {"message": "Task updated successfully", "data": task}
    

    def get_clients(self, db: Session):
        
        users = (
            db.query(User)
            .options(joinedload(User.organization))  # 🔥 eager load
            .filter(User.role == 1)
            .all()
        )

        return [
            {
                "organization_id": user.organization.id,
                "organization_name": user.organization.organization_name,
                "user_id": user.id,
                "user_name": user.name,
                "role": user.role
            }
            for user in users
        ]


# 🔥 instance
ClientInstance = ClientController()