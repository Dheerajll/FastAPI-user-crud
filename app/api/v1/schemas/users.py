from pydantic import BaseModel

class CreateUser(BaseModel):
    name:str
    email:str
    passowrd:str
    role:str

class ShowUser(BaseModel):
    id:int
    name:str
    email:str
    role:str
    is_active:bool

class Message(BaseModel):
    status:str

class User(ShowUser):
    password_hash:str

class Login(BaseModel):
    username:str
    password:str

class Token(BaseModel):
    access_token:str
    token_type :str = "Bearer"