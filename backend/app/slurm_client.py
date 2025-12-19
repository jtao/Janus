import httpx
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class SlurmClient:
    def __init__(self):
        self.base_url = settings.SLURMRESTD_URL
        self.api_version = settings.SLURMRESTD_VERSION
        self.is_mock = settings.MOCK_SLURM

    def _get_headers(self, username: str):
        # In prod, generate a real JWT signed with the key shared with slurmrestd
        # or pass the user's token if configured for direct auth
        return {
            "X-SLURM-USER-NAME": username,
            "X-SLURM-USER-TOKEN": "dummy_token_for_mock", # Replace with real JWT generation
            "Content-Type": "application/json"
        }

    async def submit_job(self, username: str, script: str, job_name: str):
        if self.is_mock:
            return 12345 + len(job_name) # Mock ID

        url = f"{self.base_url}/slurm/{self.api_version}/job/submit"
        payload = {
            "script": script,
            "job": {
                "name": job_name,
                "current_working_directory": f"/home/{username}"
            }
        }
        
        async with httpx.AsyncClient() as client:
            resp = await client.post(url, json=payload, headers=self._get_headers(username))
            resp.raise_for_status()
            data = resp.json()
            # Slurm v0.0.40 returns { "job_id": 123, ... }
            return data.get("job_id")

    async def get_job_state(self, username: str, slurm_job_id: int):
        if self.is_mock:
            return "RUNNING"

        url = f"{self.base_url}/slurm/{self.api_version}/job/{slurm_job_id}"
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(url, headers=self._get_headers(username))
                if resp.status_code == 404:
                    return "COMPLETED" # Assuming cleaned up
                resp.raise_for_status()
                data = resp.json()
                # Parse specific to version
                jobs = data.get("jobs", [])
                if not jobs:
                    return "UNKNOWN"
                return jobs[0].get("job_state", "UNKNOWN")
            except Exception as e:
                logger.error(f"Slurm error: {e}")
                return "UNKNOWN"

    async def cancel_job(self, username: str, slurm_job_id: int):
        if self.is_mock:
            return True
            
        url = f"{self.base_url}/slurm/{self.api_version}/job/{slurm_job_id}"
        async with httpx.AsyncClient() as client:
            resp = await client.delete(url, headers=self._get_headers(username))
            return resp.status_code == 200

slurm_client = SlurmClient()
