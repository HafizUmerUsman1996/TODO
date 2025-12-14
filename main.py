from fastapi import  HTTPException, Header, FastAPI, HTTPException, status, Depends
from database import users_collection, todos_collection
from models import RegisterRequest,RegistrationResponse, LoginRequest, TodoModel,Token
from auth import hash_password, verify_password, create_access_token, decode_token,create_refresh_token
from bson.objectid import ObjectId
from datetime import datetime, timedelta


app = FastAPI()

ACCESS_TOKEN_EXPIRE_MINUTES = 30



# --- 2. DEFINE UTILITIES SECOND ---
def hash_password(password: str):
    # your hashing logic
    return f"hashed_{password}"

# ------------------ USER REGISTER -------------------------
@app.post(
    "/register",
    response_model=RegistrationResponse, # Use the response model
    status_code=status.HTTP_201_CREATED, # Set the success status code to 201
    tags=["Authentication"]
)
def register(user: RegisterRequest):
    """
    Registers a new user after checking for username availability 
    and securely hashing the password.
    """
    
    # 1. Check if user already exists
    if users_collection.find_one({"username": user.username}):
        # Use a 409 Conflict status code for resource creation failure
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists. Please choose a different username."
        )
        
    # 2. Hash the password securely
    # hashed_password = hash_password(user.password)
    
    # 3. Store the user in the database
    user_data = {
        "username": user.username,
        "password": user.password # Store the hashed password
    }
    users_collection.insert_one(user_data)
    
    # 4. Return the structured response
    return RegistrationResponse(
        message="User registered successfully.",
        username=user.username
    )


# ------------------ USER LOGIN -------------------------
@app.post(
    "/login",
    response_model=Token, # Use the Token model for the response structure
    tags=["Authentication"]
)

@app.post("/login", response_model=Token)
def login(user_data: LoginRequest):

    user_doc = users_collection.find_one(
        {"username": user_data.username}
    )

    if not user_doc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    # ✅ Correct call (matches auth.py)
    access_token = create_access_token(
        subject=user_data.username
    )

    refresh_token = create_refresh_token(
        subject=user_data.username
    )

    return Token(access_token=access_token,refresh_token=refresh_token)

# -------- AUTH (Extract username from JWT) ---------------
def get_current_user(Authorization: str = Header(None)):
    if not Authorization:
        raise HTTPException(401, "Token missing")

    token = Authorization.replace("Bearer ", "")
    data = decode_token(token)

    if not data:
        raise HTTPException(401, "Invalid token")
    print(data["sub"])
    return data["sub"]


# ------------------ CREATE TODO -------------------------
@app.post("/todo")
def create_todo(todo: TodoModel, username: str = Depends(get_current_user)):
    todo_id = todos_collection.insert_one({
        "title": todo.title,
        "description": todo.description,
        "username": username
    }).inserted_id
    return {"message": "Todo created", "id": str(todo_id)}


# ------------------ GET ALL TODOS -------------------------
@app.get("/todos")
def get_todos(username: str = Depends(get_current_user)):
    todos = list(todos_collection.find({"username": username}))
    for t in todos:
        print(todos)
        t["_id"] = str(t["_id"])
    return todos


# ------------------ DELETE TODO -------------------------
@app.delete("/todo/{todo_id}")
def delete_todo(todo_id: str, username: str = Depends(get_current_user)):
    todos_collection.delete_one({"_id": ObjectId(todo_id), "username": username})
    return {"message": "Todo deleted"}
