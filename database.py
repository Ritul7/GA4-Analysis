# Session is like an 'staging zone', which establishes all the coversations and transactions with the database

import os
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from dotenv import load_dotenv

load_dotenv()

db_url = os.getenv("DB_URL")
engine = create_engine(db_url)                                                        #engine is used for connection with the database(which database)
session = sessionmaker(autoflush=False, autocommit=False, bind=engine)     #sessionmaker is a configurable factory, produces a session when called   
base = declarative_base()

# "autoflush" automatically flushes the the pending changes in the database.
# "autocommit transaction ko establish krne ke liye

