from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from app.config import settings
from app.database import get_db
from app.models import User
from sqlalchemy.orm import Session
import httpx

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/token")

# In production, cache JWKS
jwks_client = httpx.Client()

def get_jwks():
    try:
        discovery = jwks_client.get(f"{settings.OIDC_ISSUER}/.well-known/openid-configuration").json()
        jwks = jwks_client.get(discovery["jwks_uri"]).json()
        return jwks
    except Exception as e:
        print(f"Error fetching JWKS: {e}")
        return {}

def verify_oidc_token(token: str):
    # Simplified verification for brevity. Use a library like pyjwkest for full JWKS support
    # Here we assume validation of the ID Token from CILogon
    # For the frontend->backend auth, we use our own session JWT
    pass

def create_access_token(data: dict):
    to_encode = data.copy()
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_sub: str = payload.get("sub")
        if user_sub is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    user = db.query(User).filter(User.sub == user_sub).first()
    if user is None:
        raise credentials_exception
    return user
