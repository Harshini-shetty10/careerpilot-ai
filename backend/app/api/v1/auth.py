from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timezone
from pymongo.errors import DuplicateKeyError
from starlette.concurrency import run_in_threadpool

from app.models.user import UserRegister, UserLogin, TokenResponse, UserOut
from app.core.database import users_collection
from app.core.security import hash_password, verify_password, create_access_token
from app.core.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(payload: UserRegister):
    if len(payload.password.encode()) > 72:
        raise HTTPException(status_code=400, detail="Password must be at most 72 bytes")
    existing = await users_collection.find_one({"email": payload.email.lower()})
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user_doc = {
        "name": payload.name,
        "email": payload.email.lower(),
        "hashed_password": await run_in_threadpool(hash_password, payload.password),
        "role": "student",
        "created_at": datetime.now(timezone.utc),
    }
    try:
        result = await users_collection.insert_one(user_doc)
    except DuplicateKeyError:
        raise HTTPException(status_code=409, detail="Email already registered")
    user_doc["_id"] = result.inserted_id

    token = create_access_token({"sub": str(result.inserted_id)})
    return TokenResponse(
        access_token=token,
        user=UserOut(
            id=str(user_doc["_id"]),
            name=user_doc["name"],
            email=user_doc["email"],
            role=user_doc["role"],
            created_at=user_doc["created_at"],
        ),
    )


@router.post("/login", response_model=TokenResponse)
async def login(payload: UserLogin):
    user = await users_collection.find_one({"email": payload.email.lower()})
    if not user or not await run_in_threadpool(verify_password, payload.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"sub": str(user["_id"])})
    return TokenResponse(
        access_token=token,
        user=UserOut(
            id=str(user["_id"]),
            name=user["name"],
            email=user["email"],
            role=user.get("role", "student"),
            created_at=user["created_at"],
        ),
    )


@router.get("/me", response_model=UserOut)
async def get_me(current_user: dict = Depends(get_current_user)):
    return UserOut(
        id=current_user["_id"],
        name=current_user["name"],
        email=current_user["email"],
        role=current_user.get("role", "student"),
        created_at=current_user["created_at"],
    )
