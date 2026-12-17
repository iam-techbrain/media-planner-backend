from sqlalchemy import Boolean, Column, Date, Integer, SmallInteger, String, ForeignKey, DateTime, Text, Index
from sqlalchemy.orm import relationship
from app.database import Base
from sqlalchemy.sql import func
from sqlalchemy.dialects.mysql import LONGTEXT


# ==========================
# 🔹 ORGANIZATION TABLE
# ==========================
class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    organization_name = Column(String(100), nullable=False)

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    users = relationship("User", back_populates="organization")
    day_wise_tasks = relationship("DayWiseTask", back_populates="organization")
    task_assests = relationship("DayWiseTaskAssests", back_populates="organization")
    comments = relationship("DayWiseComment", back_populates="organization")


# ==========================
# 🔹 USER TABLE
# ==========================
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    role = Column(Integer, default=1, nullable=False)
    password = Column(String(255), nullable=False)
    password_code = Column(String(255))

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    organization = relationship("Organization", back_populates="users")
    day_wise_tasks = relationship("DayWiseTask", back_populates="user")
    task_assests = relationship("DayWiseTaskAssests", back_populates="user")

    comments = relationship("DayWiseComment",foreign_keys="[DayWiseComment.user_id]",back_populates="user")

    auth_id_comments = relationship("DayWiseComment",foreign_keys="[DayWiseComment.auth_id]",back_populates="auth_user")


# ==========================
# 🔹 DAY WISE TASK
# ==========================
class DayWiseTask(Base):
    __tablename__ = "day_wise_tasks"

    id = Column(Integer, primary_key=True, index=True)

    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    post_title = Column(String(255), nullable=True)
    post_description = Column(String(255), nullable=True)
    no_of_posts = Column(Integer, default=0)
    types_of_posts = Column(String(255), nullable=True)
    content_caption = Column(String(255), nullable=True)
    platform = Column(String(255), nullable=True)
    day = Column(Integer, default=0)
    date = Column(Date, nullable=True)

    status = Column(SmallInteger, default=1, nullable=False)

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    organization = relationship("Organization", back_populates="day_wise_tasks")
    user = relationship("User", back_populates="day_wise_tasks")



# ==========================
# 🔹 DAY WISE TASK ASSETS
# ==========================
class DayWiseTaskAssests(Base):
    __tablename__ = "day_wise_task_assests"

    id = Column(Integer, primary_key=True, index=True)

    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    file_type = Column(String(255), nullable=True)
    file = Column(Text)
    day = Column(Integer, default=0)
    date = Column(Date, nullable=True)
    status = Column(Integer, default=1, nullable=False)
    approval_status = Column(Integer, default=0, nullable=False)

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    organization = relationship("Organization", back_populates="task_assests")
    user = relationship("User", back_populates="task_assests")


# ==========================
# 🔹 DAY WISE COMMENTS
# ==========================
class DayWiseComment(Base):
    __tablename__ = "day_wise_comments"

    id = Column(Integer, primary_key=True, index=True)

    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    day = Column(Integer, default=0)
    date = Column(Date, nullable=False)
    comment = Column(Text, nullable=False)

    auth_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    role = Column(Integer, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    organization = relationship("Organization", back_populates="comments")

    user = relationship("User", foreign_keys=[user_id], back_populates="comments")

    # ✅ FIXED NAME (important)
    auth_user = relationship("User",foreign_keys=[auth_id],back_populates="auth_id_comments")

    __table_args__ = (
        Index("idx_comment_user_org", "user_id", "organization_id"),
        Index("idx_comment_fast", "user_id", "organization_id", "day"),  # 🔥 main speed index
    )


# ==========================
# 🔹 DEVELOPER TABLE
# ==========================
class Developer(Base):
    __tablename__ = "developer"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())