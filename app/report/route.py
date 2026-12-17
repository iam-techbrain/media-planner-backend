from datetime import date as dt_date
from typing import Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session
from app.database import get_db

from app.report.controller import DashboardInstance


Dashboardreport = APIRouter(prefix="", tags=["Admin Dashboard Report"])


# =====================================
# 🔹 GET Total client in Admin Dasboard 
# =====================================
@Dashboardreport.get("/count_of_total_client", status_code=status.HTTP_200_OK)
async def total_client(db: Session = Depends(get_db)):
    return DashboardInstance.total_client(db)

# ============================================
# 🔹 GET Total Upload Assests in Admin Dasboard 
# =============================================

@Dashboardreport.get("/count_of_total_client_upload_assets", status_code=status.HTTP_200_OK)
async def total_client_upload_assets(
    date: Optional[dt_date] = None,
    db: Session = Depends(get_db)):
    return DashboardInstance.total_client_upload_assets(date, db)


# ================================================
# 🔹 GET Total Approval Pending in Admin Dasboard 
# ===============================================

@Dashboardreport.get("/count_of_admin_aproval_pending", status_code=status.HTTP_200_OK)
async def total_admin_aproval_pendding(
    date: Optional[dt_date] = None,
    db: Session = Depends(get_db)):
    return DashboardInstance.total_admin_aproval_pendding(date, db)


# =======================================================
# 🔹 GET Total Client Approval Pending in Admin Dasboard 
# =======================================================

@Dashboardreport.get("/count_of_client_aproval_pendding", status_code=status.HTTP_200_OK)
async def total_client_aproval_pendding(
    date: Optional[dt_date] = None,
    db: Session = Depends(get_db)):
    return DashboardInstance.total_client_aproval_pendding(date, db)


