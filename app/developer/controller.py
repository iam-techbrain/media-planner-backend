from datetime import date, datetime
from typing import Any, Dict, Type

from fastapi import Depends, Header, HTTPException
from jose import JWTError, jwt
from sqlalchemy import Boolean, Date, DateTime, Integer, SmallInteger
from sqlalchemy.orm import Session

from app import models
from app.Auth.auth import create_access_token
from app.config import ALGORITHM, SECRET_KEY
from app.database import get_db
from app.utils import hash_password, verify_password

# 5 core tables managed by the Developer Portal
TABLE_REGISTRY: Dict[str, Dict[str, Any]] = {
    "organizations": {
        "label": "Organizations",
        "model": models.Organization,
    },
    "users": {
        "label": "Users",
        "model": models.User,
    },
    "day_wise_tasks": {
        "label": "Day Wise Tasks",
        "model": models.DayWiseTask,
    },
    "day_wise_task_assests": {
        "label": "Day Wise Task Assets",
        "model": models.DayWiseTaskAssests,
    },
    "day_wise_comments": {
        "label": "Day Wise Comments",
        "model": models.DayWiseComment,
    },
}

AUTO_COLUMNS = {"id", "created_at", "updated_at"}


def get_current_developer(
    authorization: str = Header(None),
    db: Session = Depends(get_db),
) -> models.Developer:
    """Validate Bearer JWT issued for a developer."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")

    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=401, detail="Invalid authorization header")

    try:
        payload = jwt.decode(parts[1], SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    if payload.get("type") != "developer":
        raise HTTPException(status_code=403, detail="Developer access required")

    dev = db.query(models.Developer).filter(models.Developer.email == payload.get("sub")).first()
    if not dev:
        raise HTTPException(status_code=401, detail="Developer account not found")
    return dev


def _get_table_model(table_name: str) -> Type[Any]:
    entry = TABLE_REGISTRY.get(table_name)
    if not entry:
        raise HTTPException(status_code=404, detail=f"Unknown table '{table_name}'")
    return entry["model"]


def _serialize_value(val: Any) -> Any:
    if isinstance(val, (datetime, date)):
        return val.isoformat()
    return val


def _column_type_name(col) -> str:
    col_type = col.type
    if isinstance(col_type, (Integer, SmallInteger)):
        return "integer"
    if isinstance(col_type, Boolean):
        return "boolean"
    if isinstance(col_type, DateTime):
        return "datetime"
    if isinstance(col_type, Date):
        return "date"
    return "string"


def _coerce_value(col, val: Any) -> Any:
    if val is None or val == "":
        return None
    col_type = col.type
    try:
        if isinstance(col_type, (Integer, SmallInteger)):
            return int(val)
        if isinstance(col_type, Boolean):
            if isinstance(val, bool):
                return val
            return str(val).lower() in ("true", "1", "yes")
        if isinstance(col_type, DateTime):
            if isinstance(val, datetime):
                return val
            return datetime.fromisoformat(str(val))
        if isinstance(col_type, Date):
            if isinstance(val, date):
                return val
            return date.fromisoformat(str(val)[:10])
    except (ValueError, TypeError) as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid value for '{col.name}': {val}",
        ) from exc
    return str(val)


def _get_columns_meta(model: Type[Any]):
    return [
        {
            "name": col.name,
            "type": _column_type_name(col),
            "nullable": bool(col.nullable),
            "primary_key": bool(col.primary_key),
            "auto": col.name in AUTO_COLUMNS,
        }
        for col in model.__table__.columns
    ]


class DeveloperController:
    def login(self, request, db: Session):
        dev = db.query(models.Developer).filter(models.Developer.email == request.email).first()
        if not dev or not verify_password(request.password, dev.password):
            return {
                "success": False,
                "message": "Invalid developer credentials",
                "access_token": None,
            }

        token = create_access_token(
            {"sub": dev.email, "type": "developer", "developer_id": dev.id}
        )
        return {
            "success": True,
            "message": "Developer login successful",
            "access_token": token,
            "token_type": "bearer",
            "developer": {
                "id": dev.id,
                "name": dev.name,
                "email": dev.email,
            },
        }

    def get_tables_summary(self, db: Session):
        tables = []
        for key, entry in TABLE_REGISTRY.items():
            model = entry["model"]
            count = db.query(model).count()
            tables.append(
                {
                    "name": key,
                    "label": entry["label"],
                    "count": count,
                    "columns": _get_columns_meta(model),
                }
            )
        return {"success": True, "tables": tables}

    def get_table_rows(self, table_name: str, db: Session):
        model = _get_table_model(table_name)
        rows = db.query(model).order_by(model.id.desc()).all()
        col_names = [col.name for col in model.__table__.columns]
        serialized = [
            {col: _serialize_value(getattr(row, col)) for col in col_names}
            for row in rows
        ]
        return {
            "success": True,
            "table": table_name,
            "label": TABLE_REGISTRY[table_name]["label"],
            "columns": _get_columns_meta(model),
            "count": len(serialized),
            "rows": serialized,
        }

    def create_row(self, table_name: str, data: Dict[str, Any], db: Session):
        model = _get_table_model(table_name)
        kwargs: Dict[str, Any] = {}

        for col in model.__table__.columns:
            if col.name in AUTO_COLUMNS:
                continue
            if col.name in data:
                val = _coerce_value(col, data[col.name])
                if table_name == "users" and col.name == "password" and val:
                    val = hash_password(val)
                kwargs[col.name] = val

        if table_name == "users" and "password" in data and "password_code" not in kwargs:
            kwargs["password_code"] = data["password"]

        try:
            record = model(**kwargs)
            db.add(record)
            db.commit()
            db.refresh(record)
        except Exception as exc:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        col_names = [col.name for col in model.__table__.columns]
        return {
            "success": True,
            "message": f"Record created in {table_name}",
            "row": {col: _serialize_value(getattr(record, col)) for col in col_names},
        }

    def update_row(self, table_name: str, record_id: int, data: Dict[str, Any], db: Session):
        model = _get_table_model(table_name)
        record = db.query(model).filter(model.id == record_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="Record not found")

        for col in model.__table__.columns:
            if col.name in AUTO_COLUMNS or col.name not in data:
                continue
            raw_val = data[col.name]
            if table_name == "users" and col.name == "password":
                # Keep existing hash if password wasn't changed or is blank
                if not raw_val or raw_val == getattr(record, "password"):
                    continue
                setattr(record, "password_code", str(raw_val))
                setattr(record, "password", hash_password(str(raw_val)))
                continue
            setattr(record, col.name, _coerce_value(col, raw_val))

        try:
            db.commit()
            db.refresh(record)
        except Exception as exc:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        col_names = [col.name for col in model.__table__.columns]
        return {
            "success": True,
            "message": f"Record {record_id} updated in {table_name}",
            "row": {col: _serialize_value(getattr(record, col)) for col in col_names},
        }

    def delete_row(self, table_name: str, record_id: int, db: Session):
        model = _get_table_model(table_name)
        record = db.query(model).filter(model.id == record_id).first()
        if not record:
            raise HTTPException(status_code=404, detail="Record not found")

        try:
            db.delete(record)
            db.commit()
        except Exception as exc:
            db.rollback()
            raise HTTPException(status_code=400, detail=str(exc)) from exc

        return {
            "success": True,
            "message": f"Record {record_id} deleted from {table_name}",
        }


DeveloperInstance = DeveloperController()
