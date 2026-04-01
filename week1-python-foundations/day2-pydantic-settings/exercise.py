"""Day 2 — Pydantic + pydantic-settings"""
from pydantic import BaseModel, Field, validator
from pydantic_settings import BaseSettings
from typing import Optional
import json


# SECTION 1: BaseModel for request/response validation

class ChatRequest(BaseModel):
    session_id: str = ""
    message: str

class DocumentInfo(BaseModel):
    file_id: str
    filename: str
    chunks: int = 0

# Try creating instances
req = ChatRequest(session_id="abc", message="hello")
print(f"Request: {req}")
print(f"Dict: {req.model_dump()}")
print(f"JSON: {req.model_dump_json()}")

# Pydantic coerces types
req2 = ChatRequest(session_id=123, message="test")   # 123 becomes "123"
print(f"\nCoerced: session_id type = {type(req2.session_id)}, value = {req2.session_id!r}")

# Validation error demo
try:
    bad = ChatRequest(session_id="x")    # missing required 'message'
except Exception as e:
    print(f"\nValidation error (expected):\n{e}")


# SECTION 2: Nested models
class ChatResponse(BaseModel):
    session_id: str
    message: str
    sources: list[str] = []

response = ChatResponse(session_id="abc", message="Here is the answer", sources=["doc1.pdf"])
print(f"\nResponse JSON: {response.model_dump_json(indent=2)}")


# SECTION 3: pydantic-settings (reads from env or .env file)
# Create a test .env file first
with open(".env.test", "w") as f:
    f.write("""
APP_NAME=MyChatbot
MAX_TOKENS=2000
DEBUG=true
""")

class AppConfig(BaseSettings):
    app_name: str = Field("DefaultBot", env="APP_NAME")
    max_tokens: int = Field(1000, env="MAX_TOKENS")
    debug: bool = Field(False, env="DEBUG")
    secret_key: str = Field("changeme", env="SECRET_KEY")  # has default

    class Config:
        env_file = ".env.test"
        extra = "ignore"

config = AppConfig()
print(f"\nConfig loaded from .env.test:")
print(f"  app_name  = {config.app_name!r}")
print(f"  max_tokens = {config.max_tokens}")
print(f"  debug      = {config.debug}")

# Clean up
import os
os.remove(".env.test")
