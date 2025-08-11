from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict
import httpx

app = FastAPI(title="Product Service", version="0.1.0")

# Mock database
products_db: Dict[int, dict] = {
    1: {"id": 1, "name": "Laptop", "price": 999.99, "owner_id": 1},
    2: {"id": 2, "name": "Smartphone", "price": 699.99, "owner_id": 2},
}


class ProductCreate(BaseModel):
    name: str
    price: float
    owner_id: int


class Product(ProductCreate):
    id: int


# This would be the URL of your user service in Docker network
USER_SERVICE_URL = "http://user-service:8000"


@app.get("/products/", response_model=dict)
async def list_products():
    return {"products": list(products_db.values())}


@app.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: int):
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    return products_db[product_id]


@app.post("/products/", response_model=Product, status_code=201)
async def create_product(product: ProductCreate):
    # Verify that the owner exists by calling user service
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{USER_SERVICE_URL}/users/{product.owner_id}")
            if response.status_code != 200:
                raise HTTPException(status_code=400, detail="Owner does not exist")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error verifying owner: {str(e)}")

    new_id = max(products_db.keys()) + 1 if products_db else 1
    new_product = {"id": new_id, **product.dict()}
    products_db[new_id] = new_product
    return new_product


@app.get("/products/by_user/{user_id}", response_model=dict)
async def get_products_by_user(user_id: int):
    user_products = [p for p in products_db.values() if p["owner_id"] == user_id]
    return {"products": user_products}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}