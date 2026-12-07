from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from dotenv import load_dotenv
import os

load_dotenv()

root = os.getenv("ROOT")
password = os.getenv("PASSWORD")
port = int(os.getenv("PORT"))
database = os.getenv("DATABASE")

DATABASE_URL = f"mysql+pymysql://{root}:{password}@localhost:{port}/{database}"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
