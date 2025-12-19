from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Job
from app.schemas import JobSubmit, JobResponse
from app.auth import get_current_user
from app.slurm_client import slurm_client
import re

router = APIRouter()

SAFE_JOB_NAME = re.compile(r"^[a-zA-Z0-9_-]+$")

@router.post("/", response_model=JobResponse)
async def submit_job(
    job_data: JobSubmit, 
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validation
    if not SAFE_JOB_NAME.match(job_data.job_name):
        raise HTTPException(400, "Invalid job name")

    # Construct Script
    script_lines = ["#!/bin/bash"]
    script_lines.append(f"#SBATCH --job-name={job_data.job_name}")
    script_lines.append(f"#SBATCH --nodes={job_data.nodes}")
    script_lines.append(f"#SBATCH --ntasks={job_data.ntasks}")
    script_lines.append(f"#SBATCH --time={job_data.time}")
    script_lines.append(f"#SBATCH --mem={job_data.memory}")
    
    # Sanitize commands (basic check)
    if any(bad in job_data.command_body for bad in ["sudo", "rm -rf /"]):
         raise HTTPException(400, "Unsafe commands detected")
         
    script_lines.append(job_data.command_body)
    script_content = "\n".join(script_lines)

    # Submit to Slurm
    try:
        slurm_id = await slurm_client.submit_job(current_user.username, script_content, job_data.job_name)
    except Exception as e:
        raise HTTPException(500, f"Submission failed: {str(e)}")

    # Save to DB
    new_job = Job(
        user_id=current_user.id,
        slurm_job_id=slurm_id,
        job_name=job_data.job_name,
        script_content=script_content,
        submit_params=job_data.dict(),
        status="SUBMITTED"
    )
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    return new_job

@router.get("/", response_model=list[JobResponse])
def list_jobs(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Job).filter(Job.user_id == current_user.id).order_by(Job.created_at.desc()).all()

@router.delete("/{job_id}")
async def cancel_job(job_id: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id, Job.user_id == current_user.id).first()
    if not job:
        raise HTTPException(404, "Job not found")
        
    success = await slurm_client.cancel_job(current_user.username, job.slurm_job_id)
    if success:
        job.status = "CANCELLED"
        db.commit()
        return {"status": "cancelled"}
    raise HTTPException(500, "Failed to cancel job")
