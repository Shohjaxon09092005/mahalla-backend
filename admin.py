import json
import os
import re
from datetime import datetime

from sqladmin import ModelView
from wtforms import BooleanField, FileField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired

from database import SessionLocal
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


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9\s-]", "", value)
    value = re.sub(r"[\s-]+", "-", value)
    return value.strip("-")


def parse_json_field(value):
    if value in (None, ""):
        return None
    if isinstance(value, (dict, list)):
        return value
    return json.loads(value)


def media_coerce(value):
    if value in (None, ""):
        return None
    return int(value)


def get_media_choices():
    db = SessionLocal()
    try:
        media_items = db.query(Media).all()
        choices = [("", "No media")] + [(str(item.id), f"{item.id}: {item.url}") for item in media_items]
        return choices
    finally:
        db.close()


class MediaAdmin(ModelView, model=Media):
    column_list = [Media.id, Media.url, Media.type, Media.alt_text, Media.created_at]
    form_columns = [Media.type, Media.alt_text]

    async def scaffold_form(self, form_create_rules=None):
        form = await super().scaffold_form()
        form.type = SelectField(
            "Type",
            choices=[("image", "Image"), ("video", "Video"), ("doc", "Document")],
            validators=[DataRequired()],
        )
        form.alt_text = StringField("Alt text")
        form.file = FileField("Upload file")
        return form

    async def on_model_change(self, data, model, is_created, request):
        if "file" in data:
            data.pop("file")

        form = await request.form()
        upload_file = form.get("file")

        if upload_file and hasattr(upload_file, "filename") and upload_file.filename:
            filename = f"{int(datetime.utcnow().timestamp())}_{upload_file.filename}"
            save_path = f"static/uploads/{filename}"
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, "wb") as file_handler:
                file_handler.write(await upload_file.read())
            model.url = f"/static/uploads/{filename}"

        if not model.url:
            raise ValueError("Media url is required.")

        return await super().on_model_change(data, model, is_created, request)


class NewsEventAdmin(ModelView, model=NewsEvent):
    column_list = [
        NewsEvent.id,
        NewsEvent.title,
        NewsEvent.slug,
        NewsEvent.type,
        NewsEvent.status,
        NewsEvent.published_at,
        NewsEvent.views,
    ]
    form_columns = [
        NewsEvent.title,
        NewsEvent.slug,
        NewsEvent.summary,
        NewsEvent.content,
        NewsEvent.type,
        NewsEvent.cover_image_id,
        NewsEvent.gallery,
        NewsEvent.status,
        NewsEvent.published_at,
        NewsEvent.created_by,
    ]

    async def scaffold_form(self, form_create_rules=None):
        form = await super().scaffold_form()
        form.type = SelectField("Type", choices=[("news", "News"), ("event", "Event")])
        form.status = SelectField(
            "Status", choices=[("draft", "Draft"), ("published", "Published"), ("archived", "Archived")]
        )
        form.cover_image_id = SelectField("Cover image", choices=get_media_choices(), coerce=media_coerce)
        form.summary = TextAreaField("Summary")
        form.content = TextAreaField("Content")
        form.gallery = TextAreaField("Gallery JSON")
        return form

    async def on_model_change(self, data, model, is_created, request):
        if not model.slug:
            model.slug = slugify(model.title)
        if data.get("gallery") is not None:
            model.gallery = parse_json_field(data.get("gallery"))
        return await super().on_model_change(data, model, is_created, request)


class LeadershipAdmin(ModelView, model=Leadership):
    column_list = [Leadership.id, Leadership.full_name, Leadership.position, Leadership.phone, Leadership.order]
    form_columns = [
        Leadership.full_name,
        Leadership.position,
        Leadership.phone,
        Leadership.email,
        Leadership.reception_day,
        Leadership.image_id,
        Leadership.order,
    ]

    async def scaffold_form(self, form_create_rules=None):
        form = await super().scaffold_form()
        form.image_id = SelectField("Image", choices=get_media_choices(), coerce=media_coerce)
        return form


class ChairmanProfileAdmin(ModelView, model=ChairmanProfile):
    column_list = [ChairmanProfile.id, ChairmanProfile.full_name, ChairmanProfile.position, ChairmanProfile.is_active]
    form_columns = [
        ChairmanProfile.full_name,
        ChairmanProfile.position,
        ChairmanProfile.image_id,
        ChairmanProfile.social_links,
        ChairmanProfile.is_active,
    ]

    async def scaffold_form(self, form_create_rules=None):
        form = await super().scaffold_form()
        form.image_id = SelectField("Image", choices=get_media_choices(), coerce=media_coerce)
        form.social_links = TextAreaField("Social links JSON")
        form.is_active = BooleanField("Is active")
        return form

    async def on_model_change(self, data, model, is_created, request):
        if data.get("social_links") is not None:
            model.social_links = parse_json_field(data.get("social_links"))
        return await super().on_model_change(data, model, is_created, request)


class MahallaRoleAdmin(ModelView, model=MahallaRole):
    column_list = [MahallaRole.id, MahallaRole.title, MahallaRole.order]
    form_columns = [MahallaRole.title, MahallaRole.description, MahallaRole.tasks, MahallaRole.icon_id, MahallaRole.order]

    async def scaffold_form(self, form_create_rules=None):
        form = await super().scaffold_form()
        form.icon_id = SelectField("Icon", choices=get_media_choices(), coerce=media_coerce)
        form.description = TextAreaField("Description")
        form.tasks = TextAreaField("Tasks JSON")
        return form

    async def on_model_change(self, data, model, is_created, request):
        if data.get("tasks") is not None:
            model.tasks = parse_json_field(data.get("tasks"))
        return await super().on_model_change(data, model, is_created, request)


class PageContentAdmin(ModelView, model=PageContent):
    column_list = [PageContent.id, PageContent.slug, PageContent.title]
    form_columns = [PageContent.slug, PageContent.title, PageContent.content, PageContent.extra]

    async def scaffold_form(self, form_create_rules=None):
        form = await super().scaffold_form()
        form.content = TextAreaField("Content")
        form.extra = TextAreaField("Extra JSON")
        return form

    async def on_model_change(self, data, model, is_created, request):
        if data.get("extra") is not None:
            model.extra = parse_json_field(data.get("extra"))
        return await super().on_model_change(data, model, is_created, request)


class DocumentAdmin(ModelView, model=Document):
    column_list = [Document.id, Document.title, Document.number, Document.status, Document.published_at]
    form_columns = [
        Document.title,
        Document.number,
        Document.date,
        Document.city,
        Document.content,
        Document.file_id,
        Document.status,
        Document.published_at,
    ]

    async def scaffold_form(self, form_create_rules=None):
        form = await super().scaffold_form()
        form.content = TextAreaField("Content")
        form.status = SelectField(
            "Status", choices=[("draft", "Draft"), ("published", "Published"), ("archived", "Archived")]
        )
        form.file_id = SelectField("File", choices=get_media_choices(), coerce=media_coerce)
        return form


class QuickLinkAdmin(ModelView, model=QuickLink):
    column_list = [QuickLink.id, QuickLink.title, QuickLink.url, QuickLink.order]
    form_columns = [QuickLink.title, QuickLink.url, QuickLink.icon_id, QuickLink.order]

    async def scaffold_form(self, form_create_rules=None):
        form = await super().scaffold_form()
        form.icon_id = SelectField("Icon", choices=get_media_choices(), coerce=media_coerce)
        return form


class SiteSettingsAdmin(ModelView, model=SiteSettings):
    column_list = [SiteSettings.id, SiteSettings.site_title, SiteSettings.phone, SiteSettings.email]
    form_columns = [
        SiteSettings.site_title,
        SiteSettings.address,
        SiteSettings.phone,
        SiteSettings.email,
        SiteSettings.agent_name,
        SiteSettings.map_embed_url,
        SiteSettings.social_links,
    ]

    async def scaffold_form(self, form_create_rules=None):
        form = await super().scaffold_form()
        form.map_embed_url = TextAreaField("Map embed URL")
        form.social_links = TextAreaField("Social links JSON")
        return form

    async def on_model_change(self, data, model, is_created, request):
        if data.get("social_links") is not None:
            model.social_links = parse_json_field(data.get("social_links"))
        return await super().on_model_change(data, model, is_created, request)


class FeedbackAdmin(ModelView, model=Feedback):
    column_list = [Feedback.id, Feedback.phone, Feedback.status, Feedback.created_at]
    form_columns = [Feedback.phone, Feedback.message, Feedback.status]

    async def scaffold_form(self, form_create_rules=None):
        form = await super().scaffold_form()
        form.status = SelectField(
            "Status", choices=[("new", "New"), ("in-progress", "In progress"), ("resolved", "Resolved")]
        )
        form.message = TextAreaField("Message")
        return form
