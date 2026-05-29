from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_invoice_line_items(
    request: Request,
    db: Session,
):

    query = db.query(models.InvoiceLineItems)

    invoice_line_items_all = query.all()
    invoice_line_items_all = (
        [new_data.to_dict() for new_data in invoice_line_items_all]
        if invoice_line_items_all
        else invoice_line_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_line_items_all": invoice_line_items_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_invoices(
    request: Request,
    db: Session,
):

    query = db.query(models.Invoices)

    invoices_all = query.all()
    invoices_all = (
        [new_data.to_dict() for new_data in invoices_all]
        if invoices_all
        else invoices_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_all": invoices_all},
    }
    return res


async def get_gstr2b_uploads(
    request: Request,
    db: Session,
):

    query = db.query(models.Gstr2bUploads)

    gstr2b_uploads_all = query.all()
    gstr2b_uploads_all = (
        [new_data.to_dict() for new_data in gstr2b_uploads_all]
        if gstr2b_uploads_all
        else gstr2b_uploads_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gstr2b_uploads_all": gstr2b_uploads_all},
    }
    return res


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
    }
    return res


async def get_purchase_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.PurchaseEntries)

    purchase_entries_all = query.all()
    purchase_entries_all = (
        [new_data.to_dict() for new_data in purchase_entries_all]
        if purchase_entries_all
        else purchase_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_entries_all": purchase_entries_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJ0YXhtYXJnNHVAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiYWY3MGIzMDllY2VhNDA2Yzk5ZDZiODVjZmI4ODRiYmMiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiVGF4TWFyZyIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MDY2MTI1NSwgImV4cGlyeV90aW1lIjogMTc4MDY2MTI1NX393hn_O_1aR1qYW1dKDw46SB7Ki8YYXrEY0G-9HZKeHvutCFi6suF_vPWxAmvMBwDGpgPDOncQxzWj0NyYtkcN",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_2ff334a488cc41b992803ef3cffa872b",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """1s-_gAdMfFW25Zggwzfofy0AtBODBWZNODnrjITUFrA="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    notification_type: str = raw_data.notification_type
    related_entity_type: str = raw_data.related_entity_type
    related_entity_id: Union[int, float] = raw_data.related_entity_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "is_read": is_read,
        "user_id": user_id,
        "read_at_dt": read_at_dt,
        "created_at_dt": created_at_dt,
        "notification_type": notification_type,
        "related_entity_id": related_entity_id,
        "related_entity_type": related_entity_type,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    body: str = raw_data.body
    notification_type: str = raw_data.notification_type
    related_entity_type: str = raw_data.related_entity_type
    related_entity_id: Union[int, float] = raw_data.related_entity_id
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    read_at_dt: str = convert_to_datetime(raw_data.read_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "is_read": is_read,
            "user_id": user_id,
            "read_at_dt": read_at_dt,
            "created_at_dt": created_at_dt,
            "notification_type": notification_type,
            "related_entity_id": related_entity_id,
            "related_entity_type": related_entity_type,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def get_invoice_line_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InvoiceLineItems)
    query = query.filter(and_(models.InvoiceLineItems.id == id))

    invoice_line_items_one = query.first()

    invoice_line_items_one = (
        (
            invoice_line_items_one.to_dict()
            if hasattr(invoice_line_items_one, "to_dict")
            else vars(invoice_line_items_one)
        )
        if invoice_line_items_one
        else invoice_line_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_line_items_one": invoice_line_items_one},
    }
    return res


async def post_invoice_line_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostInvoiceLineItems,
):
    invoice_id: Union[int, float] = raw_data.invoice_id
    description: str = raw_data.description
    hsn_sac: str = raw_data.hsn_sac
    quantity: float = raw_data.quantity
    rate: float = raw_data.rate
    tax_slab: float = raw_data.tax_slab
    taxable_amount: float = raw_data.taxable_amount
    cgst_amount: float = raw_data.cgst_amount
    sgst_amount: float = raw_data.sgst_amount
    igst_amount: float = raw_data.igst_amount
    line_total: float = raw_data.line_total
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "rate": rate,
        "hsn_sac": hsn_sac,
        "quantity": quantity,
        "tax_slab": tax_slab,
        "invoice_id": invoice_id,
        "line_total": line_total,
        "sort_order": sort_order,
        "cgst_amount": cgst_amount,
        "description": description,
        "igst_amount": igst_amount,
        "sgst_amount": sgst_amount,
        "taxable_amount": taxable_amount,
    }
    new_invoice_line_items = models.InvoiceLineItems(**record_to_be_added)
    db.add(new_invoice_line_items)
    db.commit()
    db.refresh(new_invoice_line_items)
    invoice_line_items_inserted_record = new_invoice_line_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "invoice_line_items_inserted_record": invoice_line_items_inserted_record
        },
    }
    return res


async def put_invoice_line_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInvoiceLineItemsId,
):
    id: str = raw_data.id
    invoice_id: Union[int, float] = raw_data.invoice_id
    description: str = raw_data.description
    hsn_sac: str = raw_data.hsn_sac
    quantity: float = raw_data.quantity
    rate: float = raw_data.rate
    tax_slab: float = raw_data.tax_slab
    taxable_amount: float = raw_data.taxable_amount
    cgst_amount: float = raw_data.cgst_amount
    sgst_amount: float = raw_data.sgst_amount
    igst_amount: float = raw_data.igst_amount
    line_total: float = raw_data.line_total
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.InvoiceLineItems)
    query = query.filter(and_(models.InvoiceLineItems.id == id))
    invoice_line_items_edited_record = query.first()

    if invoice_line_items_edited_record:
        for key, value in {
            "id": id,
            "rate": rate,
            "hsn_sac": hsn_sac,
            "quantity": quantity,
            "tax_slab": tax_slab,
            "invoice_id": invoice_id,
            "line_total": line_total,
            "sort_order": sort_order,
            "cgst_amount": cgst_amount,
            "description": description,
            "igst_amount": igst_amount,
            "sgst_amount": sgst_amount,
            "taxable_amount": taxable_amount,
        }.items():
            setattr(invoice_line_items_edited_record, key, value)

        db.commit()

        db.refresh(invoice_line_items_edited_record)

        invoice_line_items_edited_record = (
            invoice_line_items_edited_record.to_dict()
            if hasattr(invoice_line_items_edited_record, "to_dict")
            else vars(invoice_line_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_line_items_edited_record": invoice_line_items_edited_record},
    }
    return res


async def delete_invoice_line_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InvoiceLineItems)
    query = query.filter(and_(models.InvoiceLineItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        invoice_line_items_deleted = record_to_delete.to_dict()
    else:
        invoice_line_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoice_line_items_deleted": invoice_line_items_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """1s-_gAdMfFW25Zggwzfofy0AtBODBWZNODnrjITUFrA="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
    }
    return res


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    business_name: str = raw_data.business_name
    gstin: str = raw_data.gstin
    state_code: str = raw_data.state_code
    phone: str = raw_data.phone
    ca_user_id: Union[int, float] = raw_data.ca_user_id

    record_to_be_added = {
        "gstin": gstin,
        "phone": phone,
        "user_id": user_id,
        "ca_user_id": ca_user_id,
        "state_code": state_code,
        "business_name": business_name,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    business_name: str = raw_data.business_name
    gstin: str = raw_data.gstin
    state_code: str = raw_data.state_code
    phone: str = raw_data.phone
    ca_user_id: Union[int, float] = raw_data.ca_user_id

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "gstin": gstin,
            "phone": phone,
            "user_id": user_id,
            "ca_user_id": ca_user_id,
            "state_code": state_code,
            "business_name": business_name,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def get_gstr2b_uploads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Gstr2bUploads)
    query = query.filter(and_(models.Gstr2bUploads.id == id))

    gstr2b_uploads_one = query.first()

    gstr2b_uploads_one = (
        (
            gstr2b_uploads_one.to_dict()
            if hasattr(gstr2b_uploads_one, "to_dict")
            else vars(gstr2b_uploads_one)
        )
        if gstr2b_uploads_one
        else gstr2b_uploads_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gstr2b_uploads_one": gstr2b_uploads_one},
    }
    return res


async def post_gstr2b_uploads(
    request: Request,
    db: Session,
    raw_data: schemas.PostGstr2bUploads,
):
    ca_user_id: Union[int, float] = raw_data.ca_user_id
    client_user_id: Union[int, float] = raw_data.client_user_id
    tax_period: str = raw_data.tax_period
    file_url: str = raw_data.file_url
    parsed_status: str = raw_data.parsed_status
    total_entries_count: Union[int, float] = raw_data.total_entries_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "file_url": file_url,
        "ca_user_id": ca_user_id,
        "tax_period": tax_period,
        "created_at_dt": created_at_dt,
        "parsed_status": parsed_status,
        "updated_at_dt": updated_at_dt,
        "client_user_id": client_user_id,
        "total_entries_count": total_entries_count,
    }
    new_gstr2b_uploads = models.Gstr2bUploads(**record_to_be_added)
    db.add(new_gstr2b_uploads)
    db.commit()
    db.refresh(new_gstr2b_uploads)
    gstr2b_uploads_inserted_record = new_gstr2b_uploads.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gstr2b_uploads_inserted_record": gstr2b_uploads_inserted_record},
    }
    return res


async def put_gstr2b_uploads_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGstr2bUploadsId,
):
    id: str = raw_data.id
    ca_user_id: Union[int, float] = raw_data.ca_user_id
    client_user_id: Union[int, float] = raw_data.client_user_id
    tax_period: str = raw_data.tax_period
    file_url: str = raw_data.file_url
    parsed_status: str = raw_data.parsed_status
    total_entries_count: Union[int, float] = raw_data.total_entries_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Gstr2bUploads)
    query = query.filter(and_(models.Gstr2bUploads.id == id))
    gstr2b_uploads_edited_record = query.first()

    if gstr2b_uploads_edited_record:
        for key, value in {
            "id": id,
            "file_url": file_url,
            "ca_user_id": ca_user_id,
            "tax_period": tax_period,
            "created_at_dt": created_at_dt,
            "parsed_status": parsed_status,
            "updated_at_dt": updated_at_dt,
            "client_user_id": client_user_id,
            "total_entries_count": total_entries_count,
        }.items():
            setattr(gstr2b_uploads_edited_record, key, value)

        db.commit()

        db.refresh(gstr2b_uploads_edited_record)

        gstr2b_uploads_edited_record = (
            gstr2b_uploads_edited_record.to_dict()
            if hasattr(gstr2b_uploads_edited_record, "to_dict")
            else vars(gstr2b_uploads_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gstr2b_uploads_edited_record": gstr2b_uploads_edited_record},
    }
    return res


async def delete_gstr2b_uploads_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Gstr2bUploads)
    query = query.filter(and_(models.Gstr2bUploads.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        gstr2b_uploads_deleted = record_to_delete.to_dict()
    else:
        gstr2b_uploads_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gstr2b_uploads_deleted": gstr2b_uploads_deleted},
    }
    return res


async def get_purchase_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseEntries)
    query = query.filter(and_(models.PurchaseEntries.id == id))

    purchase_entries_one = query.first()

    purchase_entries_one = (
        (
            purchase_entries_one.to_dict()
            if hasattr(purchase_entries_one, "to_dict")
            else vars(purchase_entries_one)
        )
        if purchase_entries_one
        else purchase_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_entries_one": purchase_entries_one},
    }
    return res


async def post_purchase_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostPurchaseEntries,
):
    upload_id: Union[int, float] = raw_data.upload_id
    client_user_id: Union[int, float] = raw_data.client_user_id
    tax_period: str = raw_data.tax_period
    supplier_name: str = raw_data.supplier_name
    supplier_gstin: str = raw_data.supplier_gstin
    invoice_number: str = raw_data.invoice_number
    invoice_date: str = convert_to_datetime(raw_data.invoice_date)
    taxable_value: float = raw_data.taxable_value
    igst: float = raw_data.igst
    cgst: float = raw_data.cgst
    sgst: float = raw_data.sgst
    total_tax: float = raw_data.total_tax
    itc_eligibility: str = raw_data.itc_eligibility
    confirmation_status: str = raw_data.confirmation_status
    client_remark: str = raw_data.client_remark
    confirmed_at_dt: str = convert_to_datetime(raw_data.confirmed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "cgst": cgst,
        "igst": igst,
        "sgst": sgst,
        "total_tax": total_tax,
        "upload_id": upload_id,
        "tax_period": tax_period,
        "invoice_date": invoice_date,
        "client_remark": client_remark,
        "created_at_dt": created_at_dt,
        "supplier_name": supplier_name,
        "taxable_value": taxable_value,
        "updated_at_dt": updated_at_dt,
        "client_user_id": client_user_id,
        "invoice_number": invoice_number,
        "supplier_gstin": supplier_gstin,
        "confirmed_at_dt": confirmed_at_dt,
        "itc_eligibility": itc_eligibility,
        "confirmation_status": confirmation_status,
    }
    new_purchase_entries = models.PurchaseEntries(**record_to_be_added)
    db.add(new_purchase_entries)
    db.commit()
    db.refresh(new_purchase_entries)
    purchase_entries_inserted_record = new_purchase_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_entries_inserted_record": purchase_entries_inserted_record},
    }
    return res


async def put_purchase_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPurchaseEntriesId,
):
    id: str = raw_data.id
    upload_id: Union[int, float] = raw_data.upload_id
    client_user_id: Union[int, float] = raw_data.client_user_id
    tax_period: str = raw_data.tax_period
    supplier_name: str = raw_data.supplier_name
    supplier_gstin: str = raw_data.supplier_gstin
    invoice_number: str = raw_data.invoice_number
    invoice_date: str = convert_to_datetime(raw_data.invoice_date)
    taxable_value: float = raw_data.taxable_value
    igst: float = raw_data.igst
    cgst: float = raw_data.cgst
    sgst: float = raw_data.sgst
    total_tax: float = raw_data.total_tax
    itc_eligibility: str = raw_data.itc_eligibility
    confirmation_status: str = raw_data.confirmation_status
    client_remark: str = raw_data.client_remark
    confirmed_at_dt: str = convert_to_datetime(raw_data.confirmed_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PurchaseEntries)
    query = query.filter(and_(models.PurchaseEntries.id == id))
    purchase_entries_edited_record = query.first()

    if purchase_entries_edited_record:
        for key, value in {
            "id": id,
            "cgst": cgst,
            "igst": igst,
            "sgst": sgst,
            "total_tax": total_tax,
            "upload_id": upload_id,
            "tax_period": tax_period,
            "invoice_date": invoice_date,
            "client_remark": client_remark,
            "created_at_dt": created_at_dt,
            "supplier_name": supplier_name,
            "taxable_value": taxable_value,
            "updated_at_dt": updated_at_dt,
            "client_user_id": client_user_id,
            "invoice_number": invoice_number,
            "supplier_gstin": supplier_gstin,
            "confirmed_at_dt": confirmed_at_dt,
            "itc_eligibility": itc_eligibility,
            "confirmation_status": confirmation_status,
        }.items():
            setattr(purchase_entries_edited_record, key, value)

        db.commit()

        db.refresh(purchase_entries_edited_record)

        purchase_entries_edited_record = (
            purchase_entries_edited_record.to_dict()
            if hasattr(purchase_entries_edited_record, "to_dict")
            else vars(purchase_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_entries_edited_record": purchase_entries_edited_record},
    }
    return res


async def delete_purchase_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseEntries)
    query = query.filter(and_(models.PurchaseEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        purchase_entries_deleted = record_to_delete.to_dict()
    else:
        purchase_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_entries_deleted": purchase_entries_deleted},
    }
    return res


async def get_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))

    invoices_one = query.first()

    invoices_one = (
        (
            invoices_one.to_dict()
            if hasattr(invoices_one, "to_dict")
            else vars(invoices_one)
        )
        if invoices_one
        else invoices_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_one": invoices_one},
    }
    return res


async def post_invoices(
    request: Request,
    db: Session,
    raw_data: schemas.PostInvoices,
):
    client_user_id: Union[int, float] = raw_data.client_user_id
    invoice_number: str = raw_data.invoice_number
    invoice_date: str = convert_to_datetime(raw_data.invoice_date)
    buyer_name: str = raw_data.buyer_name
    buyer_gstin: str = raw_data.buyer_gstin
    buyer_address: str = raw_data.buyer_address
    place_of_supply: str = raw_data.place_of_supply
    supply_type: str = raw_data.supply_type
    total_taxable_value: float = raw_data.total_taxable_value
    total_cgst: float = raw_data.total_cgst
    total_sgst: float = raw_data.total_sgst
    total_igst: float = raw_data.total_igst
    total_tax: float = raw_data.total_tax
    grand_total: float = raw_data.grand_total
    status: str = raw_data.status
    pdf_url: str = raw_data.pdf_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "pdf_url": pdf_url,
        "total_tax": total_tax,
        "buyer_name": buyer_name,
        "total_cgst": total_cgst,
        "total_igst": total_igst,
        "total_sgst": total_sgst,
        "buyer_gstin": buyer_gstin,
        "grand_total": grand_total,
        "supply_type": supply_type,
        "invoice_date": invoice_date,
        "buyer_address": buyer_address,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "client_user_id": client_user_id,
        "invoice_number": invoice_number,
        "place_of_supply": place_of_supply,
        "total_taxable_value": total_taxable_value,
    }
    new_invoices = models.Invoices(**record_to_be_added)
    db.add(new_invoices)
    db.commit()
    db.refresh(new_invoices)
    invoices_inserted_record = new_invoices.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_inserted_record": invoices_inserted_record},
    }
    return res


async def put_invoices_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInvoicesId,
):
    id: str = raw_data.id
    client_user_id: Union[int, float] = raw_data.client_user_id
    invoice_number: str = raw_data.invoice_number
    invoice_date: str = convert_to_datetime(raw_data.invoice_date)
    buyer_name: str = raw_data.buyer_name
    buyer_gstin: str = raw_data.buyer_gstin
    buyer_address: str = raw_data.buyer_address
    place_of_supply: str = raw_data.place_of_supply
    supply_type: str = raw_data.supply_type
    total_taxable_value: float = raw_data.total_taxable_value
    total_cgst: float = raw_data.total_cgst
    total_sgst: float = raw_data.total_sgst
    total_igst: float = raw_data.total_igst
    total_tax: float = raw_data.total_tax
    grand_total: float = raw_data.grand_total
    status: str = raw_data.status
    pdf_url: str = raw_data.pdf_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))
    invoices_edited_record = query.first()

    if invoices_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "pdf_url": pdf_url,
            "total_tax": total_tax,
            "buyer_name": buyer_name,
            "total_cgst": total_cgst,
            "total_igst": total_igst,
            "total_sgst": total_sgst,
            "buyer_gstin": buyer_gstin,
            "grand_total": grand_total,
            "supply_type": supply_type,
            "invoice_date": invoice_date,
            "buyer_address": buyer_address,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "client_user_id": client_user_id,
            "invoice_number": invoice_number,
            "place_of_supply": place_of_supply,
            "total_taxable_value": total_taxable_value,
        }.items():
            setattr(invoices_edited_record, key, value)

        db.commit()

        db.refresh(invoices_edited_record)

        invoices_edited_record = (
            invoices_edited_record.to_dict()
            if hasattr(invoices_edited_record, "to_dict")
            else vars(invoices_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_edited_record": invoices_edited_record},
    }
    return res


async def delete_invoices_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Invoices)
    query = query.filter(and_(models.Invoices.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        invoices_deleted = record_to_delete.to_dict()
    else:
        invoices_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"invoices_deleted": invoices_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """1s-_gAdMfFW25Zggwzfofy0AtBODBWZNODnrjITUFrA=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
