from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.core.database import get_db
from app.models.models import Announcement, User
from app.schemas.schemas import AnnouncementOut, AnnouncementCreate
from app.routers.auth import get_current_user, require_role, get_owner_community_ids

router = APIRouter()

@router.get("", response_model=List[AnnouncementOut])
def list_announcements(community_id: Optional[int] = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    q = db.query(Announcement).filter(
        (Announcement.expire_at == None) | (Announcement.expire_at >= datetime.now())
    ).order_by(Announcement.is_top.desc(), Announcement.created_at.desc())
    if community_id: q = q.filter(Announcement.community_id == community_id)
    if current_user.role == "owner":
        community_ids = get_owner_community_ids(current_user, db)
        q = q.filter(Announcement.community_id.in_(community_ids))
    return q.all()

@router.post("", response_model=AnnouncementOut)
def create_announcement(data: AnnouncementCreate, db: Session = Depends(get_db), _: Announcement = require_role("admin", "manager")):
    a = Announcement(**data.dict()); db.add(a); db.commit(); db.refresh(a); return a

@router.delete("/{aid}")
def delete_announcement(aid: int, db: Session = Depends(get_db), _: Announcement = require_role("admin", "manager")):
    a = db.query(Announcement).filter(Announcement.id == aid).first()
    if not a: raise HTTPException(status_code=404, detail="公告不存在")
    db.delete(a); db.commit(); return {"message": "删除成功"}
