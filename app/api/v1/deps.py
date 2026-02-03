from fastapi import Depends,HTTPException,status
from app.core.security import decode_token
from fastapi.security import OAuth2PasswordBearer
from app.core.config import settings
from app.db.repository.users import get_user
from app.api.v1.schemas.users import ShowUser
from app.services.permissions import require_role,Roles
import jwt

outh2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")

async def get_current_user(token:str = Depends(outh2_scheme)) -> ShowUser:
    credentials_exception = HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail="Couldn't validate credentials",
        headers={"WWW-Authenticate-":"Bearer"}
    )
    payload = decode_token(token)

    username = payload.get('email')
    if not username:
        raise credentials_exception
    user = await get_user(username)
    return ShowUser(**(dict(user)))

async def get_current_active_user(current_user:ShowUser = Depends(get_current_user)):
    if current_user.is_active:
        return current_user
    raise HTTPException(status_code=404,detail="Inactive user.")
    

def require_agent(user=Depends(get_current_active_user)):
    try:
        require_role(user,allowed_roles=[Roles.agent])
        return user
    except PermissionError:
        raise HTTPException(status_code=401,detail="Forbidden")
        