from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
import requests

from models import Product
from database import session, engine
import database_models
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

database_models.Base.metadata.create_all(bind=engine)

MEASUREMENT_ID = os.getenv("MEASUREMENT_ID")                # Measurement ID is for identifying the property (GA4 property)
API_SECRET = os.getenv("API_SECRET")                        # API_SECRET is for allowing our backend to send data to GA4 (authenic user)


def send_event(event_name, params):
    url = f"https://www.google-analytics.com/mp/collect?measurement_id={MEASUREMENT_ID}&api_secret={API_SECRET}"

    payload = {
        "client_id": "123456.789012",
        "events": [
            {
                "name": event_name,
                "params": {
                    **params,
                    "engagement_time_msec": 100,
                    "session_id": 1,
                    "debug_mode": 1
                }
            }
        ]
    }

    try:
        print("Sending event: ", payload)
        response = requests.post(url, json=payload)
        print("Status: ", response.status_code)
        print("Response: ", response.text)

    except Exception as e:
        print("GA4 Error:", e)

def get_db():                       # DB dependency
    db = session()
    try:
        yield db
    finally:
        db.close()

def init_db():
    db = session()

    if db.query(database_models.Product).first() is None:
        initial_products = [
            {"id": 1, "name": "Brush", "desc": "A very good brush", "price": 99, "quantity": 10},
            {"id": 2, "name": "Bat", "desc": "Mongoose Bat", "price": 995, "quantity": 4},
            {"id": 3, "name": "Car", "desc": "Range Rover", "price": 120000, "quantity": 3},
            {"id": 4, "name": "Bottle", "desc": "Gammaedge Bottle", "price": 49, "quantity": 1}
        ]

        for product in initial_products:
            db.add(database_models.Product(**product))
        db.commit()

    db.close()

init_db()

@app.get("/")
def health():
    return {"message": "All is good!!"}


@app.get("/products")                                       # To get all the productss
def get_products(db: Session = Depends(get_db)):
    products = db.query(database_models.Product).all()

    send_event("view_products", {"count": len(products)})

    return products


@app.get("/products/{id}")
def get_product_by_id(id: int, db: Session = Depends(get_db)):
    product = db.query(database_models.Product).filter(database_models.Product.id == id).first()

    if product:
        send_event("view_product", {"product_id": id})
        return product

    return {"message": "Product not found"}


@app.post("/products")
def add_product(product: Product, db: Session = Depends(get_db)):
    new_product = database_models.Product(**product.model_dump())

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    send_event("create_product", {
        "product_name": product.name,
        "price": product.price
    })

    return new_product


@app.put("/products/{id}")
def update_product(id: int, product: Product, db: Session = Depends(get_db)):
    existing = db.query(database_models.Product).filter(database_models.Product.id == id).first()

    if not existing:
        return {"message": "Product not found"}

    for key, value in product.model_dump().items():
        setattr(existing, key, value)

    db.commit()

    send_event("update_product", {"product_id": id})

    return {"message": "Product updated successfully"}


@app.delete("/products/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):
    product = db.query(database_models.Product).filter(database_models.Product.id == id).first()

    if not product:
        return {"message": "Product not found"}

    db.delete(product)
    db.commit()

    send_event("delete_product", {"product_id": id})

    return {"message": "Deleted successfully"}