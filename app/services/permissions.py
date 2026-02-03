from app.api.v1.schemas.users import ShowUser
class Roles:
    customer:str = 'customer'
    agent:str = 'agent'
    admin:str = 'admin'

def require_role(user:ShowUser,allowed_roles:list[str]):
    if user.role not in allowed_roles:
        raise PermissionError("No permission..")