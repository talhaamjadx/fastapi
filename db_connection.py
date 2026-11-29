import os;
from dotenv import load_dotenv;
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

load_dotenv();

url = URL.create(
    drivername=os.getenv("DRIVER_NAME"),
    username=os.getenv("USERNAME"),
    password=os.getenv("PASSWORD"),
    host=os.getenv("HOST"),
    port=os.getenv("PORT"),
    database=os.getenv("DATABASE")
)

engine = create_engine(url)
