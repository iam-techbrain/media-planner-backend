from sqlalchemy import select, func
from asyncio import tasks
from datetime import date as dt_date
from urllib import request
from sqlalchemy.orm import Session
from app import models
from app.models import User,DayWiseTaskAssests




class DashboardController:

# ======================================
# 🔹 GET Total client in Admin Dasboard 
# ======================================

    def total_client(self, db: Session):

        stmt = select(func.count(User.id)).where(User.role == 1)

        total_clients = db.execute(stmt).scalar()

        return {
            "status": True,
            "total_clients": total_clients
            
            }

# ============================================
# 🔹 GET Total Upload Assests in Admin Dasboard 
# =============================================

    def total_client_upload_assets(self, date, db: Session):

        # ✅ default today
        filter_date = date if date else dt_date.today()

        stmt = (
            select(func.count(DayWiseTaskAssests.id))
            .join(User, User.id == DayWiseTaskAssests.user_id)
            .where(
                User.role == 1,                         # 🔥 only clients
                DayWiseTaskAssests.date == filter_date  # 🔥 date filter
            )
        )

        total_assets = db.execute(stmt).scalar()

        return {
            "status": True,
            "date": str(filter_date),
            "total_assets": total_assets
        }
    

# ===============================================
# 🔹 GET Total Approval Pending in Admin Dasboard 
# ===============================================

    def total_admin_aproval_pendding(self, date, db: Session):

        filter_date = date if date else dt_date.today()

        stmt = (
            select(func.count(DayWiseTaskAssests.id))
            .where(
                DayWiseTaskAssests.status == 1,
                DayWiseTaskAssests.date == filter_date
            )
        )

        total_pending = db.execute(stmt).scalar() or 0

        return {
            "status": True,
            "date": str(filter_date),
            "total_pending_assets": total_pending
        }
    

# =======================================================
# 🔹 GET Total Client Approval Pending in Admin Dasboard 
# =======================================================

    def total_client_aproval_pendding(self, date, db: Session):

        filter_date = date if date else dt_date.today()

        stmt = (
            select(func.count(DayWiseTaskAssests.id))
            .where(
                DayWiseTaskAssests.status == 2,
                DayWiseTaskAssests.date == filter_date
            )
        )

        total_pending = db.execute(stmt).scalar() or 0

        return {
            "status": True,
            "date": str(filter_date),
            "total_pending_assets": total_pending
        }

# 🔥 instance
DashboardInstance = DashboardController()