from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import Visitor, User
from app.schemas.schemas import VisitorOut, VisitorCreate, VisitorApprove
from app.routers.auth import get_current_user, require_role, get_owner_house_ids, require_owner_house_access

router = APIRouter()

@router.get("", response_model=List[VisitorOut])
def list_visitors(status: Optional[str] = None, community_id: Optional[int] = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Visitor).order_by(Visitor.visit_date.desc())
    if status: q = q.filter(Visitor.status == status)
    if community_id: q = q.filter(Visitor.community_id == community_id)
    if current_user.role == "owner":
        house_ids = get_owner_house_ids(current_user, db)
        q = q.filter(Visitor.house_id.in_(house_ids))
    return q.all()

@router.post("", response_model=VisitorOut)
def create_visitor(data: VisitorCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role == "owner":
        require_owner_house_access(data.house_id, current_user, db)
    v = Visitor(**data.dict()); db.add(v); db.commit(); db.refresh(v); return v

@router.post("/{vid}/approve")
def approve_visitor(vid: int, data: VisitorApprove, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    v = db.query(Visitor).filter(Visitor.id == vid).first()
    if not v: raise HTTPException(status_code=404, detail="访客记录不存在")
    if current_user.role == "owner":
        require_owner_house_access(v.house_id, current_user, db)
    elif current_user.role not in ["admin", "manager", "staff"]:
        raise HTTPException(status_code=403, detail="无权审批")
    v.status = "approved" if data.approved else "rejected"
    db.commit()
    return {"message": "已批准" if data.approved else "已拒绝"}

@router.post("/{vid}/checkin")
def checkin_visitor(vid: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    v = db.query(Visitor).filter(Visitor.id == vid).first()
    if not v: raise HTTPException(status_code=404, detail="访客记录不存在")
    if current_user.role == "owner":
        require_owner_house_access(v.house_id, current_user, db)
    elif current_user.role not in ["admin", "manager", "staff"]:
        raise HTTPException(status_code=403, detail="无权操作")
    v.status = "checked_in"; v.checked_in_at = datetime.now(); db.commit(); return {"message": "已签到"}

@router.post("/{vid}/checkout")
def checkout_visitor(vid: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    v = db.query(Visitor).filter(Visitor.id == vid).first()
    if not v: raise HTTPException(status_code=404, detail="访客记录不存在")
    if current_user.role == "owner":
        require_owner_house_access(v.house_id, current_user, db)
    elif current_user.role not in ["admin", "manager", "staff"]:
        raise HTTPException(status_code=403, detail="无权操作")
    v.status = "checked_out"; v.checked_out_at = datetime.now(); db.commit(); return {"message": "已签离"}
