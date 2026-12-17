from fastapi import APIRouter, Depends, status,  UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.day_wise_task import schemas
from app.day_wise_task.schemas import Clientrequest, Clientrequestupdate
from app.day_wise_task.controller import ClientInstance

# from fastapi import Security
# from fastapi.security import HTTPBearer
# from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# security = HTTPBearer()

client = APIRouter(prefix="/clientrequest", tags=["Client Request"])

@client.post("/create")
async def create_client_request(request: Clientrequest, db: Session = Depends(get_db), 
    # token: HTTPAuthorizationCredentials = Depends(security)
    ):
    return ClientInstance.create_client_request(request, db)


# ======================================
# 🔹 CREATE CLIENT REQUEST upload Excel
# =====================================

@client.post("/upload-excel/{user_id}/{organization_id}")
async def upload_excel(
    user_id: int,                    # ✅ add this
    organization_id: int,            # ✅ add this
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    return await ClientInstance.create_client_request_upload_excel(
        user_id, organization_id, file, db
    )


@client.get("/", status_code=status.HTTP_201_CREATED)
async def get_all_tasks(db: Session = Depends(get_db)):
    return ClientInstance.create_client_request_getallData(db)


@client.get("/tasks/{id}")
async def get_task_by_id(id: int, db: Session = Depends(get_db)):
    return ClientInstance.get_task_by_id(id, db)

@client.get("/tasks/{user_id}/{organization_id}")
async def get_task_by_user_and_organization(user_id: int, organization_id: int, db: Session = Depends(get_db)):
    return ClientInstance.get_task_by_user_and_organization(user_id, organization_id, db)

# ===============================
# 🔹 CREATE CLIENT REQUEST update
# ===============================

@client.put("/tasks/{user_id}/{organization_id}/{day}")
async def update_task(
    user_id: int,
    organization_id: int,
    day: int,
    request: Clientrequestupdate,
    db: Session = Depends(get_db)
):
    return ClientInstance.update_task_by_user_org_day(
        user_id, organization_id, day, request, db
    )

@client.put("/tasks/{task_id}")
async def update_task(
    task_id: int,
    request: Clientrequestupdate,
    db: Session = Depends(get_db)
):
    return ClientInstance.update_task_by_id(task_id, request, db)


@client.get("/allclients", status_code=status.HTTP_200_OK)
def get_all_clients(db: Session = Depends(get_db)):
    return ClientInstance.get_clients(db)
    