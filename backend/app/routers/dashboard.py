from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from sqlalchemy import func
from decimal import Decimal
from app.core.database import get_db
from app.models.models import Community, House, Bill, RepairOrder, Visitor, Announcement, User, Building
from app.routers.auth import get_current_user, get_owner_house_ids, get_owner_community_ids
from app.schemas.schemas import OwnerDashboardOut, OwnerDashboardStats, OwnerHouseOut

router = APIRouter()

@router.get("")
def dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    total_communities = db.query(Community).count()
    total_houses = db.query(House).count()
    total_owners = db.query(House).filter(House.owner_name != None).count()
    unpaid_bills = db.query(Bill).filter(Bill.status == "unpaid").count()
    total_unpaid = db.query(func.coalesce(func.sum(Bill.amount + Bill.late_fee - Bill.paid_amount), 0)).filter(Bill.status == "unpaid").scalar()
    pending_repairs = db.query(RepairOrder).filter(RepairOrder.status.in_(["pending", "assigned", "processing"])).count()
    today = datetime.now().replace(hour=0, minute=0, second=0)
    today_visitors = db.query(Visitor).filter(Visitor.visit_date >= today).count()

    # Monthly revenue (last 6 months)
    monthly_revenue = []
    for i in range(5, -1, -1):
        month_start = (datetime.now().replace(day=1) - timedelta(days=i*30)).replace(day=1)
        month_end = month_start + timedelta(days=32)
        revenue = db.query(func.coalesce(func.sum(Bill.paid_amount), 0)).filter(
            Bill.paid_at >= month_start, Bill.paid_at < month_end
        ).scalar()
        monthly_revenue.append({"month": month_start.strftime("%Y-%m"), "revenue": float(revenue or 0)})

    # Bill stats
    bill_stats = []
    for status in ["unpaid", "paid", "overdue"]:
        count = db.query(Bill).filter(Bill.status == status).count()
        amount = db.query(func.coalesce(func.sum(Bill.amount + Bill.late_fee), 0)).filter(Bill.status == status).scalar()
        bill_stats.append({"status": status, "count": count, "amount": float(amount or 0)})

    recent_repairs = db.query(RepairOrder).order_by(RepairOrder.created_at.desc()).limit(5).all()
    announcements = db.query(Announcement).filter(
        (Announcement.expire_at == None) | (Announcement.expire_at >= datetime.now())
    ).order_by(Announcement.is_top.desc(), Announcement.created_at.desc()).limit(5).all()

    return {
        "stats": {
            "total_communities": total_communities,
            "total_houses": total_houses,
            "total_owners": total_owners,
            "unpaid_bills": unpaid_bills,
            "total_unpaid_amount": float(total_unpaid or 0),
            "pending_repairs": pending_repairs,
            "today_visitors": today_visitors,
        },
        "monthly_revenue": monthly_revenue,
        "bill_stats": bill_stats,
        "recent_repairs": recent_repairs,
        "announcements": announcements,
    }

@router.get("/owner", response_model=OwnerDashboardOut)
def owner_dashboard(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "owner":
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="仅业主可访问")

    house_ids = get_owner_house_ids(current_user, db)
    community_ids = get_owner_community_ids(current_user, db)

    # 统计
    total_houses = len(house_ids)
    unpaid_bills = db.query(Bill).filter(Bill.house_id.in_(house_ids), Bill.status == "unpaid").count() if house_ids else 0
    unpaid_amount = db.query(func.coalesce(func.sum(Bill.amount + Bill.late_fee - Bill.paid_amount), 0)).filter(
        Bill.house_id.in_(house_ids), Bill.status == "unpaid"
    ).scalar() if house_ids else 0
    pending_repairs = db.query(RepairOrder).filter(
        RepairOrder.house_id.in_(house_ids),
        RepairOrder.status.in_(["pending", "assigned", "processing"])
    ).count() if house_ids else 0
    pending_visitors = db.query(Visitor).filter(
        Visitor.house_id.in_(house_ids), Visitor.status == "pending"
    ).count() if house_ids else 0

    stats = OwnerDashboardStats(
        total_houses=total_houses,
        unpaid_bills=unpaid_bills,
        unpaid_amount=Decimal(float(unpaid_amount or 0)),
        pending_repairs=pending_repairs,
        pending_visitors=pending_visitors
    )

    # 房屋列表
    houses = []
    if house_ids:
        hs = db.query(House).filter(House.id.in_(house_ids)).all()
        for h in hs:
            building = db.query(Building).filter(Building.id == h.building_id).first()
            community = db.query(Community).filter(Community.id == h.community_id).first()
            houses.append(OwnerHouseOut(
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

    # 未缴账单列表
    unpaid_bills_list = db.query(Bill).filter(
        Bill.house_id.in_(house_ids), Bill.status == "unpaid"
    ).order_by(Bill.due_date.asc()).all() if house_ids else []

    # 最近报修工单
    recent_repairs = db.query(RepairOrder).filter(
        RepairOrder.house_id.in_(house_ids)
    ).order_by(RepairOrder.created_at.desc()).limit(5).all() if house_ids else []

    # 小区公告
    announcements = db.query(Announcement).filter(
        Announcement.community_id.in_(community_ids),
        (Announcement.expire_at == None) | (Announcement.expire_at >= datetime.now())
    ).order_by(Announcement.is_top.desc(), Announcement.created_at.desc()).limit(5).all() if community_ids else []

    return OwnerDashboardOut(
        stats=stats,
        houses=houses,
        unpaid_bills_list=unpaid_bills_list,
        recent_repairs=recent_repairs,
        announcements=announcements
    )
