from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import get_db
from .helpers import (
    ensure_name_free,
    get_group_or_404,
    get_user_or_404,
    group_out,
    name_key,
    new_invite_code,
    user_out,
)
from .models import Group, Membership, User
from .schemas import AddMemberIn, GroupIn, GroupPatch, UserPatch
from .security import hash_secret, require_admin

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])


def _admin_group(group: Group) -> dict:
    members = sorted((m.user for m in group.memberships), key=lambda u: u.name.lower())
    return {**group_out(group, include_invite=True), "members": [user_out(u) for u in members]}


# --- groups ----------------------------------------------------------------------

@router.get("/groups")
def list_groups(db: Session = Depends(get_db)):
    groups = db.scalars(select(Group).order_by(Group.name)).all()
    return {"groups": [_admin_group(g) for g in groups]}


@router.post("/groups", status_code=201)
def create_group(body: GroupIn, db: Session = Depends(get_db)):
    group = Group(name=body.name, description=body.description, invite_code=new_invite_code())
    db.add(group)
    db.commit()
    db.refresh(group)
    return _admin_group(group)


@router.patch("/groups/{group_id}")
def update_group(group_id: int, body: GroupPatch, db: Session = Depends(get_db)):
    group = get_group_or_404(db, group_id)
    if body.name is not None:
        if not body.name.strip():
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Name can't be empty")
        group.name = body.name.strip()
    if body.description is not None:
        group.description = body.description
    db.commit()
    return _admin_group(group)


@router.delete("/groups/{group_id}")
def delete_group(group_id: int, db: Session = Depends(get_db)):
    db.delete(get_group_or_404(db, group_id))
    db.commit()
    return {"ok": True}


@router.post("/groups/{group_id}/invite")
def regenerate_invite(group_id: int, db: Session = Depends(get_db)):
    """New invite code; the old link stops working."""
    group = get_group_or_404(db, group_id)
    group.invite_code = new_invite_code()
    db.commit()
    return _admin_group(group)


@router.post("/groups/{group_id}/members")
def add_member(group_id: int, body: AddMemberIn, db: Session = Depends(get_db)):
    group = get_group_or_404(db, group_id)
    user = get_user_or_404(db, body.user_id)
    if not db.get(Membership, (user.id, group.id)):
        db.add(Membership(user_id=user.id, group_id=group.id))
        db.commit()
        db.refresh(group)
    return _admin_group(group)


@router.delete("/groups/{group_id}/members/{user_id}")
def remove_member(group_id: int, user_id: int, db: Session = Depends(get_db)):
    group = get_group_or_404(db, group_id)
    membership = db.get(Membership, (user_id, group.id))
    if membership:
        db.delete(membership)
        db.commit()
        db.refresh(group)
    return _admin_group(group)


# --- people ----------------------------------------------------------------------

@router.get("/users")
def list_users(db: Session = Depends(get_db)):
    users = db.scalars(select(User).order_by(User.name_key)).all()
    return {
        "users": [
            {
                **user_out(u),
                "has_pin": bool(u.pin_hash),
                "item_count": len(u.items),
                "groups": [{"id": m.group.id, "name": m.group.name} for m in u.memberships],
            }
            for u in users
        ]
    }


@router.patch("/users/{user_id}")
def update_user(user_id: int, body: UserPatch, db: Session = Depends(get_db)):
    user = get_user_or_404(db, user_id)
    if body.name is not None:
        new_name = body.name.strip()
        if not new_name:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, "Name can't be empty")
        ensure_name_free(db, new_name, except_user_id=user.id)
        user.name, user.name_key = new_name, name_key(new_name)
    if body.pin is not None:
        user.pin_hash = hash_secret(body.pin)
        user.sessions.clear()  # log them out everywhere
    db.commit()
    return user_out(user)


@router.delete("/users/{user_id}")
def delete_user(user_id: int, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    user = get_user_or_404(db, user_id)
    if user.id == admin.id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "You can't delete yourself")
    db.delete(user)
    db.commit()
    return {"ok": True}
