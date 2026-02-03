from fastapi import APIRouter,HTTPException,Depends,Response,Cookie
from fastapi.security import OAuth2PasswordRequestForm
from app.api.v1.schemas.users import CreateUser,Message,Login,ShowUser
from app.services.users import register_user,login_user,refresh_access_token,logout_user
from app.api.v1.deps import get_current_active_user
router = APIRouter(
    tags=['auth'],
    prefix='/auth'
)

@router.post('/register')
async def register(user:CreateUser):
    try:
        user = await register_user(user)
        return Message(status="User registered..")
    except ValueError as e:
        raise HTTPException(status_code=400,detail=str(e))
        
@router.post('/login')
async def login_for_token(response:Response,login:OAuth2PasswordRequestForm = Depends()):
    try:
        return await login_user(response,login)
    except Exception as e:
        raise HTTPException(status_code=400,detail=str(e))

@router.get('/me')
async def get_me(current_user:ShowUser = Depends(get_current_active_user)):
    return current_user

@router.get('/refresh')
def refresh(response:Response,refresh_token:str = Cookie(None)):
    if not refresh_token:
        raise HTTPException(status_code=401,detail="No refresh token.")
    return refresh_access_token(response,refresh_token)

@router.get('/logout')
def logout(response:Response,current_user:ShowUser = Depends(get_current_active_user)):
    if not current_user:
        raise HTTPException(status_code=401,detail="No active user")
    return logout_user(response,current_user)
    