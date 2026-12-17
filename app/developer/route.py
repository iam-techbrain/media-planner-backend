from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.developer.controller import DeveloperInstance, get_current_developer
from app.developer.schemas import DeveloperLogin, DeveloperRecordPayload

developer_router = APIRouter(prefix="/developer", tags=["Developer"])


@developer_router.post("/login", status_code=status.HTTP_200_OK)
def developer_login(request: DeveloperLogin, db: Session = Depends(get_db)):
    return DeveloperInstance.login(request, db)


@developer_router.get("/tables", status_code=status.HTTP_200_OK)
def get_tables_summary(
    db: Session = Depends(get_db),
    _dev=Depends(get_current_developer),
):
    return DeveloperInstance.get_tables_summary(db)


@developer_router.get("/tables/{table_name}", status_code=status.HTTP_200_OK)
def get_table_rows(
    table_name: str,
    db: Session = Depends(get_db),
    _dev=Depends(get_current_developer),
):
    return DeveloperInstance.get_table_rows(table_name, db)


@developer_router.post("/tables/{table_name}", status_code=status.HTTP_201_CREATED)
def create_table_row(
    table_name: str,
    payload: DeveloperRecordPayload,
    db: Session = Depends(get_db),
    _dev=Depends(get_current_developer),
):
    return DeveloperInstance.create_row(table_name, payload.data, db)


@developer_router.put("/tables/{table_name}/{record_id}", status_code=status.HTTP_200_OK)
def update_table_row(
    table_name: str,
    record_id: int,
    payload: DeveloperRecordPayload,
    db: Session = Depends(get_db),
    _dev=Depends(get_current_developer),
):
    return DeveloperInstance.update_row(table_name, record_id, payload.data, db)


@developer_router.delete("/tables/{table_name}/{record_id}", status_code=status.HTTP_200_OK)
def delete_table_row(
    table_name: str,
    record_id: int,
    db: Session = Depends(get_db),
    _dev=Depends(get_current_developer),
):
    return DeveloperInstance.delete_row(table_name, record_id, db)
