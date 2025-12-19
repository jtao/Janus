from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.config import settings
from app.auth import create_access_token
import httpx
from jose import jwt

router = APIRouter()

class TokenExchangeRequest(BaseModel):
    code: str
    verifier: str

@router.post("/callback")
async def auth_callback(payload: TokenExchangeRequest, db: Session = Depends(get_db)):
    # 1. Exchange code for tokens at CILogon
    token_url = f"{settings.OIDC_ISSUER}/oauth2/token"
    async with httpx.AsyncClient() as client:
        resp = await client.post(token_url, data={
            "grant_type": "authorization_code",
            "client_id": settings.CILOGON_CLIENT_ID,
            "client_secret": settings.CILOGON_CLIENT_SECRET,
            "code": payload.code,
            "redirect_uri": settings.CILOGON_REDIRECT_URI,
            "code_verifier": payload.verifier
        })
        if resp.status_code != 200:
            raise HTTPException(status_code=400, detail="Failed to exchange token")
        tokens = resp.json()

    # 2. Get User Info (verify ID token properly in prod)
    id_token = tokens["id_token"]
    # Decode unverified first to get sub, relying on direct https connection for trust in this example
    claims = jwt.get_unverified_claims(id_token)
    
    sub = claims.get("sub")
    iss = claims.get("iss")
    email = claims.get("email")
    
    # 3. Upsert User
    user = db.query(User).filter(User.sub == sub).first()
    if not user:
        # In a real app, map email/eppn to a local cluster username or strict mapping
        cluster_username = email.split("@")[0] 
        user = User(sub=sub, iss=iss, email=email, username=cluster_username)
        db.add(user)
        db.commit()
        db.refresh(user)

    # 4. Create App Session Token
    access_token = create_access_token(data={"sub": sub, "username": user.username})
    
    return {"access_token": access_token, "token_type": "bearer", "username": user.username}
