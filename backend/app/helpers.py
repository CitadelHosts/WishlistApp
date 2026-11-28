import secrets

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session, aliased

from .models import Group, Item, Membership, User


def name_key(name: str) -> str:
    return name.strip().lower()


def new_invite_code() -> str:
    return secrets.token_urlsafe(12)


def ensure_name_free(db: Session, name: str, except_user_id: int | None = None) -> None:
    existing = db.scalar(select(User).where(User.name_key == name_key(name)))
    if existing and existing.id != except_user_id:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"Someone named “{name}” already exists. Try adding a last initial!",
        )


def shares_group(db: Session, a_id: int, b_id: int) -> bool:
    m1, m2 = aliased(Membership), aliased(Membership)
    q = (
        select(func.count())
        .select_from(m1)
        .join(m2, m1.group_id == m2.group_id)
        .where(m1.user_id == a_id, m2.user_id == b_id)
    )
    return (db.scalar(q) or 0) > 0


def can_view_list(db: Session, viewer: User, owner_id: int) -> bool:
    return viewer.id == owner_id or viewer.is_admin or shares_group(db, viewer.id, owner_id)


def user_out(user: User) -> dict:
    return {"id": user.id, "name": user.name, "is_admin": user.is_admin}


def group_out(group: Group, *, include_invite: bool = False) -> dict:
    out = {
        "id": group.id,
        "name": group.name,
        "description": group.description,
        "member_count": len(group.memberships),
    }
    if include_invite:
        out["invite_code"] = group.invite_code
    return out


def item_out(item: Item, viewer: User) -> dict:
    out = {
        "id": item.id,
        "owner_id": item.owner_id,
        "title": item.title,
        "url": item.url,
        "notes": item.notes,
        "price": item.price,
        "priority": item.priority,
        "created_at": item.created_at.isoformat(),
    }
    # The owner never learns what has been claimed: no spoiling surprises.
    if item.owner_id != viewer.id:
        claim = item.claim
        out["claim"] = (
            {
                "by_id": claim.claimer_id,
                "by_name": claim.claimer.name,
                "is_me": claim.claimer_id == viewer.id,
                "claimed_at": claim.claimed_at.isoformat(),
            }
            if claim
            else None
        )
    return out


def get_group_or_404(db: Session, group_id: int) -> Group:
    group = db.get(Group, group_id)
    if not group:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Group not found")
    return group


def get_item_or_404(db: Session, item_id: int) -> Item:
    item = db.get(Item, item_id)
    if not item:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item not found")
    return item


def get_user_or_404(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Person not found")
    return user
