from typing import Optional

from pydantic import BaseModel


class User(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class Confirm(BaseModel):
    email: str
    username: Optional[str] = None
    confirmation_code: Optional[str] = None
