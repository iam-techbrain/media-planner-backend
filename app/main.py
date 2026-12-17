from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from jose import jwt, JWTError
import time
import logging
import app.models

from app.config import SECRET_KEY, ALGORITHM
from app.database import Base, engine, SessionLocal
from app.Auth.route import router as auth_router
from app.day_wise_task.route import client as client_router
from app.day_wise_task_assests.route import TaskAssests
from app.report.route import Dashboardreport
from app.day_wise_comments.route import Comment
from app.developer.route import developer_router
from app.seeds import seed_all
from fastapi.staticfiles import StaticFiles

# ==========================
# 🔥 LOGGER SETUP
# ==========================
logger = logging.getLogger("uvicorn")

# ==========================
# 🔥 APP INIT
# ==========================
app = FastAPI(title="Production FastAPI")

# ==========================
# 🔥 CORS SETUP
# ==========================
origins = [
    "https://mediaplanner.digiritual.com",
    "https://www.mediaplanner.digiritual.com",
    "https://mediaplanner.thecodebrains.com",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"https://.*\.(pages|workers)\.dev",
    # allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================
# 🔥 LOGGING MIDDLEWARE
# ==========================
@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    start_time = time.time()

    response = await call_next(request)

    process_time = time.time() - start_time

    logger.info(
        {
            "method": request.method,
            "path": request.url.path,
            "status": response.status_code,
            "time": f"{process_time:.4f}s",
        }
    )

    return response

# ==========================
# 🔐 JWT AUTH MIDDLEWARE
# ==========================
# @app.middleware("http")
# async def auth_middleware(request: Request, call_next):

#     if request.method == "OPTIONS":
#         return await call_next(request)

#     public_routes = ["/auth/login", "/auth/register"]
#     public_prefixes = ["/docs", "/redoc", "/openapi.json"]

#     if request.url.path in public_routes or any(
#         request.url.path.startswith(prefix) for prefix in public_prefixes
#     ):
#         return await call_next(request)

#     auth_header = request.headers.get("Authorization")

#     if not auth_header:
#         return JSONResponse(status_code=401, content={
#             "success": False,
#             "message": "Authorization header missing",
#             "data": [],
#             "error": None
#         })

#     try:
#         parts = auth_header.split()

#         if len(parts) != 2:
#             raise ValueError("Invalid header format")

#         scheme, token = parts

#         if scheme.lower() != "bearer":
#             raise ValueError("Invalid scheme")

#         payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

#         user = payload.get("sub")

#         if user is None:
#             raise ValueError("Invalid token payload")

#         request.state.user = user
#         request.state.role = payload.get("role", "user")

#     except JWTError as e:
#         logger.error(f"JWT Error: {str(e)}")
#         return JSONResponse(status_code=401, content={
#             "success": False,
#             "message": "Token expired or invalid",
#             "data": [],
#             "error": None
#         })

#     except ValueError as e:
#         return JSONResponse(status_code=401, content={
#             "success": False,
#             "message": str(e),
#             "data": [],
#             "error": None
#         })

#     return await call_next(request)

# ==========================
# 🔐 JWT AUTH MIDDLEWARE
# ==========================

# @app.middleware("http")
# async def auth_middleware(request: Request, call_next):

#     public_routes = [
#         "/auth/login",
#         "/auth/register",
#         "/docs",
#         "/openapi.json"
#     ]

#     # public routes skip
#     if request.url.path.startswith(tuple(public_routes)):
#         return await call_next(request)

#     auth_header = request.headers.get("Authorization")

#     if not auth_header:
#         return JSONResponse(
#             status_code=401,
#             content={"message": "Authorization header missing"}
#         )

#     try:
#         scheme, token = auth_header.split()

#         if scheme.lower() != "bearer":
#             raise ValueError("Invalid scheme")

#         payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

#         # 🔥 attach user
#         request.state.user = payload.get("sub")

#     except (JWTError, ValueError):
#         return JSONResponse(
#             status_code=401,
#             content={"message": "Invalid or expired token"}
#         )

#     return await call_next(request)


app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
# app.mount("/uploads", StaticFiles(directory="/home/ubuntu/MediaPlannerFastApi/uploads"), name="uploads")

# ==========================
# 🔥 DB INIT
# ==========================
Base.metadata.create_all(bind=engine)

with SessionLocal() as _db:
    seed_all(_db)

# ==========================
# 🔥 ROUTERS
# ==========================
app.include_router(auth_router)
app.include_router(client_router)
app.include_router(TaskAssests)
app.include_router(Comment)
app.include_router(Dashboardreport)
app.include_router(developer_router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}