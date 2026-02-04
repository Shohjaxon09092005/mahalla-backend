from datetime import datetime

from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from database import Base


class Media(Base):
    __tablename__ = "media"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, nullable=False)
    type = Column(String(50), nullable=False)
    alt_text = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)


class NewsEvent(Base):
    __tablename__ = "news_events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, index=True, nullable=False)
    summary = Column(Text)
    content = Column(Text)
    type = Column(String(20), nullable=False)
    cover_image_id = Column(Integer, ForeignKey("media.id"))
    gallery = Column(JSON)
    views = Column(Integer, default=0)
    published_at = Column(DateTime)
    status = Column(String(20), default="draft")
    created_by = Column(String(150))
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    cover_image = relationship("Media")


class Leadership(Base):
    __tablename__ = "leadership"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(200), nullable=False)
    position = Column(String(200), nullable=False)
    phone = Column(String(50))
    email = Column(String(150))
    reception_day = Column(String(100))
    image_id = Column(Integer, ForeignKey("media.id"))
    order = Column(Integer, default=0)

    image = relationship("Media")


class ChairmanProfile(Base):
    __tablename__ = "chairman_profiles"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(200), nullable=False)
    position = Column(String(200), nullable=False)
    image_id = Column(Integer, ForeignKey("media.id"))
    social_links = Column(JSON)
    is_active = Column(Boolean, default=True)

    image = relationship("Media")


class MahallaRole(Base):
    __tablename__ = "mahalla_roles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    tasks = Column(JSON)
    icon_id = Column(Integer, ForeignKey("media.id"))
    order = Column(Integer, default=0)

    icon = relationship("Media")


class PageContent(Base):
    __tablename__ = "page_contents"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(200), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=False)
    content = Column(Text)
    extra = Column(JSON)


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    number = Column(String(100))
    date = Column(Date)
    city = Column(String(150))
    content = Column(Text)
    file_id = Column(Integer, ForeignKey("media.id"))
    status = Column(String(20), default="draft")
    published_at = Column(DateTime)

    file = relationship("Media")


class QuickLink(Base):
    __tablename__ = "quick_links"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    url = Column(String(500), nullable=False)
    icon_id = Column(Integer, ForeignKey("media.id"))
    order = Column(Integer, default=0)

    icon = relationship("Media")


class SiteSettings(Base):
    __tablename__ = "site_settings"

    id = Column(Integer, primary_key=True, index=True)
    site_title = Column(String(255))
    address = Column(String(255))
    phone = Column(String(50))
    email = Column(String(150))
    agent_name = Column(String(255))
    map_embed_url = Column(Text)
    social_links = Column(JSON)


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(50), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(20), default="new")
    created_at = Column(DateTime, default=datetime.utcnow)
