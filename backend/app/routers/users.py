from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.security import get_password_hash
from app.models.models import User, UserHouse, House, Building, Community
from app.schemas.schemas import UserOut, UserCreate, UserHouseOut, UserHouseBind, OwnerHouseOut
from app.routers.auth import get_current_user, require_role, get_owner_house_ids

router = APIRouter()

@router.get("", response_model=List[UserOut])
def list_users(skip: int = 0, limit: int = 100, role: str = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(User)
    if role:
        q = q.filter(User.role == role)
    if current_user.role == "owner":
        q = q.filter(User.id == current_user.id)
    return q.offset(skip).limit(limit).all()

@router.post("", response_model=UserOut)
def create_user(data: UserCreate, db: Session = Depends(get_db), _: User = require_role("admin", "manager")):
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail="用户名已存在")
    user = User(username=data.username, password_hash=get_password_hash(data.password), real_name=data.real_name, phone=data.phone, role=data.role)
    db.add(user); db.commit(); db.refresh(user)
    return user

@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), _: User = require_role("admin")):
    user = db.query(User).filter(User.id == user_id).first()
    if not user: raise HTTPException(status_code=404, detail="用户不存在")
    user.is_active = False; db.commit()
    return {"message": "用户已禁用"}

@router.get("/{user_id}/houses", response_model=List[UserHouseOut])
def list_user_houses(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role == "owner" and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="无权查看其他用户数据")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return db.query(UserHouse).filter(UserHouse.user_id == user_id).all()

@router.post("/houses/bind", response_model=UserHouseOut)
def bind_house_to_user(data: UserHouseBind, db: Session = Depends(get_db), _: User = require_role("admin", "manager")):
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    house = db.query(House).filter(House.id == data.house_id).first()
    if not house:
        raise HTTPException(status_code=404, detail="房屋不存在")
    existing = db.query(UserHouse).filter(UserHouse.user_id == data.user_id, UserHouse.house_id == data.house_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="该房屋已绑定此用户")
    binding = UserHouse(**data.dict())
    db.add(binding); db.commit(); db.refresh(binding)
    return binding

@router.delete("/houses/{binding_id}")
def unbind_house(binding_id: int, db: Session = Depends(get_db), _: User = require_role("admin", "manager")):
    binding = db.query(UserHouse).filter(UserHouse.id == binding_id).first()
    if not binding:
        raise HTTPException(status_code=404, detail="绑定关系不存在")
    db.delete(binding); db.commit()
    return {"message": "解绑成功"}

@router.get("/my/houses", response_model=List[OwnerHouseOut])
def get_my_houses(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "owner":
        raise HTTPException(status_code=403, detail="仅业主可访问")
    house_ids = get_owner_house_ids(current_user, db)
    if not house_ids:
        return []
    results = []
    houses = db.query(House).filter(House.id.in_(house_ids)).all()
    for h in houses:
        building = db.query(Building).filter(Building.id == h.building_id).first()
        community = db.query(Community).filter(Community.id == h.community_id).first()
        results.append(OwnerHouseOut(
            house_id=h.id,
            community_id=h.community_id,
            building_id=h.building_id,
            unit_no=h.unit_no,
            floor=h.floor,
            room_no=h.room_no,
            area_sqm=h.area_sqm,
            community_name=community.name if community else "",
            building_name=building.name if building else ""
        ))
    return results
