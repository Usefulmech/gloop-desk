from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os

load_dotenv()

# db_url = os.getenv("db_url")

# engine = create_engine(db_url)


DATABASE_URL = "sqlite:///./test_ticketing.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


sessionLocal = sessionmaker(autocommit=False, autoflush=False, bind= engine)

Base = declarative_base()