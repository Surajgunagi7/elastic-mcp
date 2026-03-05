from pydantic import BaseModel
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseModel):
    ELASTIC_HOST: str = os.getenv("ELASTIC_HOST")
    ELASTIC_USER: str = os.getenv("ELASTIC_USER")
    ELASTIC_PASSWORD: str = os.getenv("ELASTIC_PASSWORD")

settings = Settings()