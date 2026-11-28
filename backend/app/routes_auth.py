from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import get_db
from .helpers import ensure_name_free, group_out, name_key, user_out
from .models import Group, Membership, User
from .schemas import (
    AdminLoginIn,
    ChangePasswordIn,
    ChangePinIn,
    PinLoginIn,
    RegisterIn,
    SetupIn,
)
from .security import (
    create_session,
    current_token,
    current_user,
    delete_session,
    hash_secret,
    throttle,
    verify_secret,
)

router = APIRouter(prefix="/api")


def _admin_exists(db: Session) -> bool:
    return db.scalar(select(User.id).where(User.is_admin.is_(True)).limit(1)) is not None


def _me(user: User) -> dict:
    groups = sorted((m.group for m in user.memberships), key=lambda g: g.name.lower())
    return {
        "user": user_out(user),
        "groups": [group_out(g) for g in groups],
    }


# --- first-run setup -----------------------------------------------------------

@router.get("/setup/status")
def setup_status(db: Session = Depends(get_db)):
    return {"needs_setup": not _admin_exists(db)}


@router.post("/setup")
def setup(body: SetupIn, db: Session = Depends(get_db)):
    if _admin_exists(db):
        raise HTTPException(status.HTTP_409_CONFLICT, "This workshop already has an admin")
    ensure_name_free(db, body.username)
    admin = User(
        name=body.username,
        name_key=name_key(body.username),
        password_hash=hash_secret(body.password),
        is_admin=True,
    )
    db.add(admin)
    db.commit()
    return {"token": create_session(db, admin), **_me(admin)}


# --- login / logout ------------------------------------------------------------

@router.post("/auth/admin-login")
def admin_login(body: AdminLoginIn, db: Session = Depends(get_db)):
    key = "admin:" + name_key(body.username)
    throttle.check(key)
    user = db.scalar(select(User).where(User.name_key == name_key(body.username)))
    if not user or not user.is_admin or not verify_secret(body.password, user.password_hash):
        throttle.fail(key)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong username or password")
    throttle.reset(key)
    return {"token": create_session(db, user), **_me(user)}


@router.post("/auth/login")
def pin_login(body: PinLoginIn, db: Session = Depends(get_db)):
    key = "pin:" + name_key(body.name)
    throttle.check(key)
    user = db.scalar(select(User).where(User.name_key == name_key(body.name)))
    if not user or not verify_secret(body.pin, user.pin_hash):
        throttle.fail(key)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Name or PIN doesn't match")
    throttle.reset(key)
    return {"token": create_session(db, user), **_me(user)}


@router.post("/auth/logout")
def logout(token: str = Depends(current_token), db: Session = Depends(get_db)):
    delete_session(db, token)
    return {"ok": True}


# --- me --------------------------------------------------------------------------

@router.get("/me")
def me(user: User = Depends(current_user)):
    return _me(user)


@router.post("/me/pin")
def change_pin(body: ChangePinIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if user.pin_hash and not verify_secret(body.current_pin, user.pin_hash):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current PIN is wrong")
    user.pin_hash = hash_secret(body.new_pin)
    db.commit()
    return {"ok": True}


@router.post("/me/password")
def change_password(
    body: ChangePasswordIn, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    if not user.is_admin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only admins have passwords")
    if not verify_secret(body.current_password, user.password_hash):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is wrong")
    user.password_hash = hash_secret(body.new_password)
    db.commit()
    return {"ok": True}


# --- joining a group via invite link --------------------------------------------

def _group_by_code(db: Session, code: str) -> Group:
    group = db.scalar(select(Group).where(Group.invite_code == code))
    if not group:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND,
            "This invite link isn't valid anymore. Ask your organizer for a fresh one!",
        )
    return group


@router.get("/join/{code}")
def join_info(code: str, db: Session = Depends(get_db)):
    group = _group_by_code(db, code)
    return {"group": group_out(group)}


@router.post("/join/{code}/register")
def join_register(code: str, body: RegisterIn, db: Session = Depends(get_db)):
    group = _group_by_code(db, code)
    ensure_name_free(db, body.name)
    user = User(name=body.name, name_key=name_key(body.name), pin_hash=hash_secret(body.pin))
    db.add(user)
    db.flush()
    db.add(Membership(user_id=user.id, group_id=group.id))
    db.commit()
    db.refresh(user)
    return {"token": create_session(db, user), **_me(user)}


@router.post("/join/{code}")
def join_existing(code: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    group = _group_by_code(db, code)
    if not db.get(Membership, (user.id, group.id)):
        db.add(Membership(user_id=user.id, group_id=group.id))
        db.commit()
        db.refresh(user)
    return _me(user)
