from fastapi import FastAPI, HTTPException, Request, Response, Cookie, Header, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from uuid import uuid4, UUID
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
import time
from datetime import datetime
import re

# Создаем экземпляр приложения FastAPI
app = FastAPI(title="Контрольная работа №2", description="Решение всех заданий")

# Секретный ключ для подписи
SECRET_KEY = "my-super-secret-key-for-signing-cookies-2025"
serializer = URLSafeTimedSerializer(SECRET_KEY)

# Хранилище пользователей
USERS_DB = {
    "alice": {"password": "alice123", "user_id": "550e8400-e29b-41d4-a716-446655440000"},
    "bob": {"password": "bob123", "user_id": "660e8400-e29b-41d4-a716-446655440001"}
}

# ==================== ЗАДАНИЕ 3.1 ====================
class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    age: Optional[int] = Field(None, ge=0, le=150)
    is_subscribed: Optional[bool] = Field(False)
    
    @field_validator('age')
    @classmethod
    def validate_age(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Возраст должен быть положительным числом')
        return v

@app.post("/create_user")
async def create_user(user: UserCreate):
    return user

# ==================== ЗАДАНИЕ 3.2 ====================
sample_products = [
    {"product_id": 123, "name": "Smartphone", "category": "Electronics", "price": 599.99},
    {"product_id": 456, "name": "Phone Case", "category": "Accessories", "price": 19.99},
    {"product_id": 789, "name": "Iphone", "category": "Electronics", "price": 1299.99},
    {"product_id": 101, "name": "Headphones", "category": "Accessories", "price": 99.99},
    {"product_id": 202, "name": "Smartwatch", "category": "Electronics", "price": 299.99}
]

@app.get("/product/{product_id}")
async def get_product(product_id: int):
    for product in sample_products:
        if product["product_id"] == product_id:
            return product
    raise HTTPException(status_code=404, detail="Product not found")

@app.get("/products/search")
async def search_products(keyword: str, category: Optional[str] = None, limit: int = 10):
    results = []
    keyword_lower = keyword.lower()
    
    for product in sample_products:
        if keyword_lower not in product["name"].lower():
            continue
        if category and product["category"].lower() != category.lower():
            continue
        results.append(product)
    
    return results[:limit]

# ==================== ЗАДАНИЕ 5.4 ====================
@app.get("/headers")
async def get_headers(request: Request):
    user_agent = request.headers.get("user-agent")
    accept_language = request.headers.get("accept-language")
    
    if not user_agent:
        raise HTTPException(status_code=400, detail="User-Agent header is required")
    
    if not accept_language:
        raise HTTPException(status_code=400, detail="Accept-Language header is required")
    
    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language
    }

# ==================== ЗАДАНИЕ 5.5 ====================
class CommonHeaders(BaseModel):
    user_agent: str = Field(..., alias="User-Agent")
    accept_language: str = Field(..., alias="Accept-Language")
    
    class Config:
        populate_by_name = True

@app.get("/headers-advanced")
async def get_headers_advanced(headers: CommonHeaders = Depends()):
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language
    }

@app.get("/info")
async def get_info(headers: CommonHeaders = Depends(), response: Response = None):
    current_time = datetime.now().isoformat()
    if response:
        response.headers["X-Server-Time"] = current_time
    
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        }
    }

# Блок для запуска (ВАЖНО!)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)