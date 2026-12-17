from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.Auth import schemas
from app.Auth.schemas import UserCreate,UserLogin
from app.Auth.controller import LoginRegisterInstance

router = APIRouter(prefix="/auth", tags=["Auth"])

@router.post("/register")
async def register(request: UserCreate, db: Session = Depends(get_db)):
    return LoginRegisterInstance.register_controller(request, db)


@router.post("/login")
async def login(request: UserLogin, db: Session = Depends(get_db)):
    return LoginRegisterInstance.login_controller(request, db)

