from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import uuid

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    sub = Column(String, unique=True, index=True) # OIDC Subject
    iss = Column(String, index=True) # OIDC Issuer
    email = Column(String)
    username = Column(String) # Mapped local posix username
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    jobs = relationship("Job", back_populates="owner")

class Job(Base):
    __tablename__ = "jobs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    slurm_job_id = Column(Integer, nullable=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    job_name = Column(String)
    status = Column(String, default="PENDING")
    script_content = Column(Text)
    submit_params = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", back_populates="jobs")
