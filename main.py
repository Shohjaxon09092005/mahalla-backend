import os
from datetime import datetime
from typing import Optional

from fastapi import Depends, FastAPI, File, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqladmin import Admin
from sqlalchemy.orm import Session

from admin import (
    ChairmanProfileAdmin,
    DocumentAdmin,
    FeedbackAdmin,
    LeadershipAdmin,
    MahallaRoleAdmin,
    MediaAdmin,
    NewsEventAdmin,
    PageContentAdmin,
    QuickLinkAdmin,
    SiteSettingsAdmin,
)
from database import Base, SessionLocal, engine
from models import (
    ChairmanProfile,
    Document,
    Feedback,
    Leadership,
    MahallaRole,
    Media,
    NewsEvent,
    PageContent,
    QuickLink,
    SiteSettings,
)


app = FastAPI(title="Mahalla API")

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

admin = Admin(app, engine)
admin.add_view(MediaAdmin)
admin.add_view(NewsEventAdmin)
admin.add_view(LeadershipAdmin)
admin.add_view(ChairmanProfileAdmin)
admin.add_view(MahallaRoleAdmin)
admin.add_view(PageContentAdmin)
admin.add_view(DocumentAdmin)
admin.add_view(QuickLinkAdmin)
admin.add_view(SiteSettingsAdmin)
admin.add_view(FeedbackAdmin)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def paginate(query, page: int, limit: int):
    total = query.count()
    items = (
        query.order_by(NewsEvent.published_at.desc(), NewsEvent.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    return {"items": items, "total": total, "page": page, "limit": limit}


class FeedbackCreate(BaseModel):
    phone: str
    message: str


@app.get("/api/news")
def get_news(
    type: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(NewsEvent).filter(NewsEvent.status == "published")
    if type:
        query = query.filter(NewsEvent.type == type)
    return paginate(query, page, limit)


@app.get("/api/events")
def get_events(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(NewsEvent).filter(NewsEvent.status == "published", NewsEvent.type == "event")
    return paginate(query, page, limit)


@app.get("/api/news/{slug}")
def get_news_detail(slug: str, db: Session = Depends(get_db)):
    news_item = db.query(NewsEvent).filter(NewsEvent.slug == slug).first()
    if not news_item:
        raise HTTPException(status_code=404, detail="News not found")
    news_item.views = (news_item.views or 0) + 1
    db.commit()
    db.refresh(news_item)
    return news_item


@app.get("/api/events/{slug}")
def get_event_detail(slug: str, db: Session = Depends(get_db)):
    event_item = db.query(NewsEvent).filter(NewsEvent.slug == slug, NewsEvent.type == "event").first()
    if not event_item:
        raise HTTPException(status_code=404, detail="Event not found")
    event_item.views = (event_item.views or 0) + 1
    db.commit()
    db.refresh(event_item)
    return event_item


@app.get("/api/leadership")
def get_leadership(db: Session = Depends(get_db)):
    return db.query(Leadership).order_by(Leadership.order.asc()).all()


@app.get("/api/chairman")
def get_chairman(db: Session = Depends(get_db)):
    return db.query(ChairmanProfile).filter(ChairmanProfile.is_active.is_(True)).first()


@app.get("/api/mahalla-roles")
def get_mahalla_roles(db: Session = Depends(get_db)):
    return db.query(MahallaRole).order_by(MahallaRole.order.asc()).all()


@app.get("/api/documents")
def get_documents(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Document).filter(Document.status == "published")
    total = query.count()
    items = (
        query.order_by(Document.published_at.desc(), Document.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    return {"items": items, "total": total, "page": page, "limit": limit}


@app.get("/api/page/{slug}")
def get_page(slug: str, db: Session = Depends(get_db)):
    page = db.query(PageContent).filter(PageContent.slug == slug).first()
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    return page


@app.get("/api/quick-links")
def get_quick_links(db: Session = Depends(get_db)):
    return db.query(QuickLink).order_by(QuickLink.order.asc()).all()


@app.get("/api/settings")
def get_settings(db: Session = Depends(get_db)):
    return db.query(SiteSettings).first()


@app.post("/api/feedback")
def send_feedback(payload: FeedbackCreate, db: Session = Depends(get_db)):
    feedback = Feedback(phone=payload.phone, message=payload.message)
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return {"success": True, "message": "Murojaat qabul qilindi", "data": feedback}


@app.post("/api/media/upload")
async def upload_media(
    file: UploadFile = File(...),
    type: str = Query("image"),
    alt_text: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    upload_dir = "static/uploads"
    os.makedirs(upload_dir, exist_ok=True)

    filename = f"{int(datetime.utcnow().timestamp())}_{file.filename}"
    file_path = os.path.join(upload_dir, filename)
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    media = Media(url=f"/static/uploads/{filename}", type=type, alt_text=alt_text)
    db.add(media)
    db.commit()
    db.refresh(media)
    return {"success": True, "data": media}


app.mount("/static", StaticFiles(directory="static"), name="static")
