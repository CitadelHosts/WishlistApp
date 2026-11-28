import re

from pydantic import BaseModel, Field, field_validator

PIN_PATTERN = r"^\d{4,8}$"


def _clean_name(v: str) -> str:
    v = re.sub(r"\s+", " ", v).strip()
    if not v:
        raise ValueError("Name can't be empty")
    return v


def _clean_url(v: str | None) -> str | None:
    if v is None:
        return None
    v = v.strip()
    if not v:
        return ""
    has_scheme = "://" in v or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:(?!\d)", v)
    if not has_scheme:
        v = "https://" + v
    if not v.lower().startswith(("http://", "https://")):
        raise ValueError("Links must start with http:// or https://")
    return v


class SetupIn(BaseModel):
    username: str = Field(min_length=1, max_length=40)
    password: str = Field(min_length=6, max_length=200)

    _name = field_validator("username")(_clean_name)


class AdminLoginIn(BaseModel):
    username: str = Field(max_length=40)
    password: str = Field(max_length=200)


class PinLoginIn(BaseModel):
    name: str = Field(max_length=40)
    pin: str = Field(max_length=8)


class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=40)
    pin: str = Field(pattern=PIN_PATTERN)

    _name = field_validator("name")(_clean_name)


class ChangePinIn(BaseModel):
    current_pin: str = Field(max_length=8)
    new_pin: str = Field(pattern=PIN_PATTERN)


class ChangePasswordIn(BaseModel):
    current_password: str = Field(max_length=200)
    new_password: str = Field(min_length=6, max_length=200)


class ItemIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    url: str = Field(default="", max_length=1000)
    notes: str = Field(default="", max_length=2000)
    price: str = Field(default="", max_length=50)
    priority: int = Field(default=2, ge=1, le=3)

    _url = field_validator("url")(_clean_url)


class ItemPatch(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    url: str | None = Field(default=None, max_length=1000)
    notes: str | None = Field(default=None, max_length=2000)
    price: str | None = Field(default=None, max_length=50)
    priority: int | None = Field(default=None, ge=1, le=3)

    _url = field_validator("url")(_clean_url)


class GroupIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    description: str = Field(default="", max_length=500)

    _name = field_validator("name")(_clean_name)


class GroupPatch(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    description: str | None = Field(default=None, max_length=500)


class AddMemberIn(BaseModel):
    user_id: int


class UserPatch(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=40)
    pin: str | None = Field(default=None, pattern=PIN_PATTERN)
