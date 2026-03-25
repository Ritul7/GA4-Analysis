from fastapi import FastAPI, Depends
from models import Product
from database import session , base , engine
import database_models
from sqlalchemy.orm import Session

app = FastAPI()

database_models.Base.metadata.create_all(bind = engine)         #this will create tables in the db for us

@app.get("/")
def health():
    return {"Message": "All is good!!"}

# Ese likhenge to db ki table me entry nhi hogi
my_products = [         
    Product(id=1,name="Brush",desc="A very good brush",price=99,quantity=10),
    Product(id=2,name="Bat",desc="Mongoose Bat",price=995,quantity=4),
    Product(id=3,name="Car",desc="Range Rover",price=120000,quantity=3),
    Product(id=4,name="Bottle",desc="Gammaedge Bottle",price=49,quantity=1)
]

# Ese likhenge to db ki table me entry hogi
def init_db():
    db = session()

    count = db.query(database_models.Product).count()

    if count == 0:
        for product in my_products:
            db.add(database_models.Product(**product.model_dump()))

        db.commit()                 # commit se hi changes table me insert honge, otherwise nhi honge

init_db()

# model_dump() is an pydantic function, which is converting product object into dictionary format. 
# ** - Unpacking operator which passess the key and value forward
# Problem ye h ki, jab jab reload hoga tb tb db ki table me insert krna chahega,and will raise error bcz PK me already exists h wo chiz, dubara kyo krni h

'''
@app.get("/products")
def get_products():
    return my_products
'''
def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

@app.get("/products")
def get_products(db: Session = Depends(get_db)):

    
    return my_products


@app.get("/products/{id}")          # Jab Jab route parameters lenge
def get_productsById(id:int):       # yha pe data type define krna pdega
    
    for product in my_products:
        if (product.id == id):
            return product
    return "Product not found"

@app.post("/products")                  # Ye krne ke liye form chahiye, swagger will provide us that functionality
def add_product(product: Product):      # Taking the 'product' and its type is Product(class) 
    my_products.append(product)         #my_products list me ek 'product' add krna h
    return my_products

@app.put("/products")
def update_product(id: int, product: Product):
    for i in range(len(my_products)):
        if (my_products[i].id == id):           # jo id input me di jayegi wahi wali entry update hogi
            my_products[i] = product
            return "Product Updated"
    return "Product Not Found"

@app.delete("/products")
def delete_product(id: int):
    for i in range(len(my_products)):
        if (my_products[i].id == id):
            my_products.pop(i)
            return "Deleted Successfully"
    return "Product not Found"

# psycopg2 is a PostgreSQL database adapter for python
