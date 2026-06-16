from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List, Tuple
from app.core.database import get_db
from app.core.security import verify_password, create_access_token, decode_token
from app.models.models import User, UserHouse, House
from app.schemas.schemas import Token, UserOut

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="无效的认证凭据")
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="无效的认证凭据")
    user = db.query(User).filter(User.id == int(user_id), User.is_active == True).first()
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在或已被禁用")
    return user

def require_role(*roles: str):
    def checker(user: User = Depends(get_current_user)):
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="权限不足")
        return user
    return Depends(checker)

def get_owner_house_ids(user: User, db: Session) -> List[int]:
    if user.role != "owner":
        return []
    bindings = db.query(UserHouse).filter(UserHouse.user_id == user.id).all()
    return [b.house_id for b in bindings]

def get_owner_community_ids(user: User, db: Session) -> List[int]:
    if user.role != "owner":
        return []
    house_ids = get_owner_house_ids(user, db)
    if not house_ids:
        return []
    houses = db.query(House).filter(House.id.in_(house_ids)).all()
    return list(set([h.community_id for h in houses]))

def get_owner_houses_and_communities(user: User, db: Session) -> Tuple[List[int], List[int]]:
    house_ids = get_owner_house_ids(user, db)
    community_ids = get_owner_community_ids(user, db)
    return house_ids, community_ids

def require_owner_house_access(house_id: int, user: User, db: Session):
    if user.role in ["admin", "manager", "staff"]:
        return True
    if user.role == "owner":
        house_ids = get_owner_house_ids(user, db)
        if house_id not in house_ids:
            raise HTTPException(status_code=403, detail="无权访问该房屋数据")
        return True
    raise HTTPException(status_code=403, detail="权限不足")

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="用户名或密码错误")
    access_token = create_access_token({"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return current_user
