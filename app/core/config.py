from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    token_secret_key :str = "thisismysecretkeyiwillchangeitsoon"
    token_expiry_time :int = 30 #minutes
    refresh_token_expiry:int = 7 #days
    ALGORITHM:str= "HS256"

    model_config = {
        "env_file":".env"
    }

settings = Settings()