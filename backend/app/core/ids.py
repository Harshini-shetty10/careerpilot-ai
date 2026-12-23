from bson import ObjectId
from fastapi import HTTPException

def object_id(value: str):
    if not ObjectId.is_valid(value):
        raise HTTPException(status_code=400, detail="Invalid record ID")
    return ObjectId(value)
