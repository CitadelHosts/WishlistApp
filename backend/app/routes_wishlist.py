from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .db import get_db
from .helpers import (
    can_view_list,
    get_group_or_404,
    get_item_or_404,
    get_user_or_404,
    group_out,
    item_out,
    user_out,
)
from .models import Claim, Item, Membership, User
from .schemas import ItemIn, ItemPatch
from .security import current_user

router = APIRouter(prefix="/api")


def _sorted_items(items: list[Item]) -> list[Item]:
    # Must-haves first, then oldest first.
    return sorted(items, key=lambda i: (-i.priority, i.id))


# --- groups as seen by members ---------------------------------------------------

@router.get("/groups/{group_id}")
def group_detail(group_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    group = get_group_or_404(db, group_id)
    if not user.is_admin and not db.get(Membership, (user.id, group.id)):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You're not in this group")

    member_ids = [m.user_id for m in group.memberships]
    counts = dict(
        db.execute(
            select(Item.owner_id, func.count())
            .where(Item.owner_id.in_(member_ids))
            .group_by(Item.owner_id)
        ).all()
    ) if member_ids else {}

    members = sorted((m.user for m in group.memberships), key=lambda u: u.name.lower())
    return {
        "group": group_out(group),
        "members": [
            {**user_out(m), "item_count": counts.get(m.id, 0), "is_me": m.id == user.id}
            for m in members
        ],
    }


# --- my wishlist -------------------------------------------------------------------

@router.get("/items/mine")
def my_items(user: User = Depends(current_user)):
    return {"items": [item_out(i, user) for i in _sorted_items(user.items)]}


@router.post("/items", status_code=201)
def create_item(body: ItemIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    item = Item(owner_id=user.id, **body.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item_out(item, user)


def _own_item(db: Session, item_id: int, user: User) -> Item:
    item = get_item_or_404(db, item_id)
    if item.owner_id != user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "That's not your wish to change")
    return item


@router.patch("/items/{item_id}")
def update_item(
    item_id: int, body: ItemPatch, user: User = Depends(current_user), db: Session = Depends(get_db)
):
    item = _own_item(db, item_id, user)
    for field, value in body.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(item, field, value)
    db.commit()
    return item_out(item, user)


@router.delete("/items/{item_id}")
def delete_item(item_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    item = _own_item(db, item_id, user)
    db.delete(item)
    db.commit()
    return {"ok": True}


# --- someone else's wishlist -----------------------------------------------------

@router.get("/users/{user_id}/items")
def user_items(user_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    owner = get_user_or_404(db, user_id)
    if not can_view_list(db, user, owner.id):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You don't share a group with this person")
    return {
        "owner": user_out(owner),
        "items": [item_out(i, user) for i in _sorted_items(owner.items)],
    }


# --- claiming ------------------------------------------------------------------------

@router.post("/items/{item_id}/claim")
def claim_item(item_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    item = get_item_or_404(db, item_id)
    if item.owner_id == user.id:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Nice try! You can't buy your own gift.")
    if not can_view_list(db, user, item.owner_id):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You don't share a group with this person")
    if item.claim:
        if item.claim.claimer_id == user.id:
            return item_out(item, user)
        raise HTTPException(
            status.HTTP_409_CONFLICT, f"{item.claim.claimer.name} is already getting this one!"
        )
    db.add(Claim(item_id=item.id, claimer_id=user.id))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Someone just grabbed this one!")
    db.refresh(item)
    return item_out(item, user)


@router.delete("/items/{item_id}/claim")
def unclaim_item(item_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    item = get_item_or_404(db, item_id)
    if not item.claim:
        return item_out(item, user)
    if item.claim.claimer_id != user.id and not user.is_admin:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Only the person who claimed it can undo that")
    db.delete(item.claim)
    db.commit()
    db.refresh(item)
    return item_out(item, user)


@router.get("/claims/mine")
def my_claims(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """My shopping list: everything I've said I'll buy, grouped by recipient."""
    by_owner: dict[int, dict] = {}
    for claim in sorted(user.claims, key=lambda c: (c.item.owner.name.lower(), c.item.id)):
        owner = claim.item.owner
        # Drop claims for people the user no longer shares a group with.
        if not can_view_list(db, user, owner.id):
            continue
        entry = by_owner.setdefault(owner.id, {"owner": user_out(owner), "items": []})
        entry["items"].append(item_out(claim.item, user))
    return {"recipients": list(by_owner.values())}
