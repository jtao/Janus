# Janus

A multi-user web interface for High Performance Computing clusters, integrating **CILogon** for authentication and **slurmrestd** for job management.

## Setup Instructions

### Prerequisites
1. Docker & Docker Compose
2. A registered CILogon Client (https://cilogon.org/oauth2/register)
   - Callback URI: `http://localhost:5173/callback`

### Configuration
Create a `.env` file in `backend/`.
```
#Database Configuration
DATABASE_URL=postgresql://slurmuser:slurmpassword@db:5432/slurmportal

#CILogon / OIDC Settings
CILOGON_CLIENT_ID=your_cilogon_client_id_here
CILOGON_CLIENT_SECRET=your_cilogon_secret_here
CILOGON_REDIRECT_URI=http://localhost:5173/callback
OIDC_ISSUER=https://cilogon.org

#Security Settings
FRONTEND_ORIGIN=http://localhost:5173
SECRET_KEY=change_this_to_a_long_random_string_in_production

#SLURM Connection
#For local dev without a real cluster, set MOCK_SLURM=true
MOCK_SLURM=true
SLURMRESTD_URL=http://slurm-host:6820
SLURMRESTD_VERSION=v0.0.40
```


## 🚀 Getting Started

1.  **Build and Run**:
    ```
    docker-compose up --build
    ```

2.  **Access the Application**:
    *   **Frontend**: Open [http://localhost:5173](http://localhost:5173) in your browser.
    *   **API Docs**: Open [http://localhost:8000/docs](http://localhost:8000/docs) to see the Swagger UI.

3.  **Login**:
    *   Click "Log in with CILogon".
    *   Select an identity provider (e.g., Google, ORCID, or your University).
    *   Upon success, you will be redirected to the Job Dashboard.

## 🛡️ Threat Model & Mitigations

This system is designed with a "Zero Trust" approach to job submission. Below are the top 8 identified threats and their mitigations.

| Threat | Description | Mitigation Implemented |
| :--- | :--- | :--- |
| **1. Identity Spoofing** | Attacker tries to submit jobs as another user. | **Trusted Header Proxy**: The backend is the *only* entity allowed to talk to `slurmrestd`. It strictly validates the OIDC identity before injecting the `X-SLURM-USER-NAME` header. |
| **2. Command Injection** | User injects malicious shell commands (e.g., `; rm -rf /`) into input fields. | **Structured Generation**: The backend generates the SBATCH script programmatically from validated fields. Inputs are sanitized, and raw script injection is restricted. |
| **3. Privilege Escalation** | User A accesses User B's job details or logs. | **Row-Level Authorization**: All database queries are scoped by `user_id`. A user can only view/cancel jobs linked to their specific OIDC `sub` (Subject ID). |
| **4. Token Theft (XSS)** | Malicious JS steals the OIDC Access Token from the browser. | **Short-Lived Sessions**: OIDC tokens are exchanged immediately. In a full production setup, we recommend moving to HttpOnly cookies for the session to prevent JS access entirely. |
| **5. Replay Attacks** | Attacker intercepts the authorization code to log in. | **PKCE Enforced**: The frontend uses Proof Key for Code Exchange (PKCE). The authorization code cannot be exchanged without the cryptographic verifier held by the client. |
| **6. Denial of Service** | User floods the scheduler with thousands of submissions. | **Rate Limiting**: (Recommended for Prod) API gateways should limit requests per IP/User to `slurmrestd` endpoints to prevent scheduler saturation. |
| **7. SSRF** | User tricks the backend into hitting internal network endpoints. | **Strict Config**: The `SLURMRESTD_URL` is defined via server-side environment variables, never user input. |
| **8. Insecure Defaults** | Running in "Mock Mode" or with debug keys in production. | **Environment Checks**: The application defaults to secure settings. `MOCK_SLURM` must be explicitly enabled to bypass real authentication. |

## 🧪 Testing

To run the backend test suite:
```
docker-compose exec backend pytest
```
