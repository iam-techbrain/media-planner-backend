from sqlalchemy.orm import Session
from fastapi import HTTPException

from app import models
from app.Auth import schemas
from app.utils import hash_password, verify_password
from app.Auth.auth import create_access_token



class LoginRegisterController:

    # ==========================
    # 🔹 REGISTER CONTROLLER
    # ==========================
    def register_controller(self, request, db: Session):

        # 1️⃣ Check user exists
        existing_user = db.query(models.User).filter(models.User.email == request.email).first()

        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")

        # 2️⃣ Create Organization
        new_org = models.Organization(
            organization_name=request.organization_name
        )

        db.add(new_org)
        db.commit()
        db.refresh(new_org)

        # 3️⃣ Create User (with organization_id)
        new_user = models.User(
            name=request.name,
            role = 1,
            email=request.email,
            password_code=request.password,
            password=hash_password(request.password),
            organization_id=new_org.id
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {
            "success": True,
            "message": "User & Organization created successfully",
            "organization_id": new_org.id,
            "user_id": new_user.id
        }


    # ==========================
    # 🔹 LOGIN CONTROLLER
    # ==========================
    def login_controller(self, request, db: Session):

        db_user = db.query(models.User).filter(models.User.email == request.email).first()

        # ❌ user not found OR password wrong
        if not db_user or not verify_password(request.password, db_user.password):
            return {
                "success": False,
                "message": "Invalid credentials",
                "access_token": None
            }

        # ✅ success
        token = create_access_token({"sub": db_user.email})

        return {
            "success": True,
            "message": "Login successful",
            "access_token": token,
            "token_type": "bearer",
             # 🔥 ADD THIS BLOCK
            "user_id": db_user.id,
            "name": db_user.name,
            "email": db_user.email,
            "role":db_user.role,
            "organization_id": db_user.organization_id,
            "organization_name": db_user.organization.organization_name if db_user.organization else None
        
    }



# 🔥 instance
LoginRegisterInstance = LoginRegisterController()