# Janus

A multi-user web interface for High Performance Computing clusters, integrating **CILogon** for authentication and **slurmrestd** for job management.

## Setup Instructions

### Prerequisites
1. Docker & Docker Compose
2. A registered CILogon Client (https://cilogon.org/oauth2/register)
   - Callback URI: `http://localhost:5173/callback`

### Configuration
Create a `.env` file in `backend/`:
