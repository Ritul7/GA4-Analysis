# This models.py is for pydantic

from pydantic import BaseModel      #Basemodel is a class that is used to define schemas, validate the data

class Product(BaseModel):           #No need of constructor when using pydantic Base model
    id:int
    name:str
    desc:str
    price:int
    quantity:int

