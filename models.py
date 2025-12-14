from pydantic import BaseModel

# --- 1. DEFINE MODELS FIRST ---
class RegisterRequest(BaseModel):
    username: str
    password: str

class RegistrationResponse(BaseModel): # <--- This must be defined before the endpoint
    message: str
    username: str

class LoginRequest(BaseModel):
    username: str
    password: str

class TodoModel(BaseModel):
    title: str
    description: str
class Token(BaseModel):
    """The standard response model for a successful login."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
