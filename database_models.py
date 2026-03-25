# This database_models is for sqlalchemy

from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()           # declarative_base is a class that is used to map classes and their attributes to the relational db automatically.

class Product(Base):   

    __tablename__ = "product"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    desc = Column(String)
    price = Column(Float)
    quantity = Column(Integer)

