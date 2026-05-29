from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Gstr2bUploads(BaseModel):
    ca_user_id: int
    client_user_id: int
    tax_period: str
    file_url: Optional[str]=None
    parsed_status: str
    total_entries_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadGstr2bUploads(BaseModel):
    ca_user_id: int
    client_user_id: int
    tax_period: str
    file_url: Optional[str]=None
    parsed_status: str
    total_entries_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class InvoiceLineItems(BaseModel):
    invoice_id: int
    description: str
    hsn_sac: Optional[str]=None
    quantity: float
    rate: float
    tax_slab: float
    taxable_amount: float
    cgst_amount: float
    sgst_amount: float
    igst_amount: float
    line_total: float
    sort_order: int


class ReadInvoiceLineItems(BaseModel):
    invoice_id: int
    description: str
    hsn_sac: Optional[str]=None
    quantity: float
    rate: float
    tax_slab: float
    taxable_amount: float
    cgst_amount: float
    sgst_amount: float
    igst_amount: float
    line_total: float
    sort_order: int
    class Config:
        from_attributes = True


class Invoices(BaseModel):
    client_user_id: int
    invoice_number: str
    invoice_date: str
    buyer_name: str
    buyer_gstin: Optional[str]=None
    buyer_address: Optional[str]=None
    place_of_supply: Optional[str]=None
    supply_type: str
    total_taxable_value: float
    total_cgst: float
    total_sgst: float
    total_igst: float
    total_tax: float
    grand_total: float
    status: str
    pdf_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadInvoices(BaseModel):
    client_user_id: int
    invoice_number: str
    invoice_date: str
    buyer_name: str
    buyer_gstin: Optional[str]=None
    buyer_address: Optional[str]=None
    place_of_supply: Optional[str]=None
    supply_type: str
    total_taxable_value: float
    total_cgst: float
    total_sgst: float
    total_igst: float
    total_tax: float
    grand_total: float
    status: str
    pdf_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    title: str
    body: str
    notification_type: str
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: int
    created_at_dt: Optional[Any]=None
    read_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    title: str
    body: str
    notification_type: str
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[Union[int, float]]=None
    is_read: int
    created_at_dt: Optional[Any]=None
    read_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    business_name: Optional[str]=None
    gstin: Optional[str]=None
    state_code: Optional[str]=None
    phone: Optional[str]=None
    ca_user_id: Optional[Union[int, float]]=None


class ReadProfiles(BaseModel):
    user_id: int
    business_name: Optional[str]=None
    gstin: Optional[str]=None
    state_code: Optional[str]=None
    phone: Optional[str]=None
    ca_user_id: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class PurchaseEntries(BaseModel):
    upload_id: int
    client_user_id: int
    tax_period: str
    supplier_name: str
    supplier_gstin: str
    invoice_number: str
    invoice_date: str
    taxable_value: float
    igst: float
    cgst: float
    sgst: float
    total_tax: float
    itc_eligibility: Optional[str]=None
    confirmation_status: str
    client_remark: Optional[str]=None
    confirmed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPurchaseEntries(BaseModel):
    upload_id: int
    client_user_id: int
    tax_period: str
    supplier_name: str
    supplier_gstin: str
    invoice_number: str
    invoice_date: str
    taxable_value: float
    igst: float
    cgst: float
    sgst: float
    total_tax: float
    itc_eligibility: Optional[str]=None
    confirmation_status: str
    client_remark: Optional[str]=None
    confirmed_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostNotifications(BaseModel):
    user_id: int = Field(...)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    notification_type: str = Field(..., max_length=50)
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[int]=None
    is_read: int = Field(...)
    created_at_dt: Optional[str]=None
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    title: str = Field(..., max_length=255)
    body: str = Field(..., max_length=100)
    notification_type: str = Field(..., max_length=50)
    related_entity_type: Optional[str]=None
    related_entity_id: Optional[int]=None
    is_read: int = Field(...)
    created_at_dt: Optional[str]=None
    read_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInvoiceLineItems(BaseModel):
    invoice_id: int = Field(...)
    description: str = Field(..., max_length=255)
    hsn_sac: Optional[str]=None
    quantity: Any = Field(...)
    rate: Any = Field(...)
    tax_slab: Any = Field(...)
    taxable_amount: Any = Field(...)
    cgst_amount: Any = Field(...)
    sgst_amount: Any = Field(...)
    igst_amount: Any = Field(...)
    line_total: Any = Field(...)
    sort_order: int = Field(...)

    class Config:
        from_attributes = True



class PutInvoiceLineItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    invoice_id: int = Field(...)
    description: str = Field(..., max_length=255)
    hsn_sac: Optional[str]=None
    quantity: Any = Field(...)
    rate: Any = Field(...)
    tax_slab: Any = Field(...)
    taxable_amount: Any = Field(...)
    cgst_amount: Any = Field(...)
    sgst_amount: Any = Field(...)
    igst_amount: Any = Field(...)
    line_total: Any = Field(...)
    sort_order: int = Field(...)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostProfiles(BaseModel):
    user_id: int = Field(...)
    business_name: Optional[str]=None
    gstin: Optional[str]=None
    state_code: Optional[str]=None
    phone: Optional[str]=None
    ca_user_id: Optional[int]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    business_name: Optional[str]=None
    gstin: Optional[str]=None
    state_code: Optional[str]=None
    phone: Optional[str]=None
    ca_user_id: Optional[int]=None

    class Config:
        from_attributes = True



class PostGstr2bUploads(BaseModel):
    ca_user_id: Union[int, float] = Field(...)
    client_user_id: Union[int, float] = Field(...)
    tax_period: str = Field(..., max_length=10)
    file_url: Optional[str]=None
    parsed_status: str = Field(..., max_length=20)
    total_entries_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGstr2bUploadsId(BaseModel):
    id: str = Field(..., max_length=100)
    ca_user_id: Union[int, float] = Field(...)
    client_user_id: Union[int, float] = Field(...)
    tax_period: str = Field(..., max_length=10)
    file_url: Optional[str]=None
    parsed_status: str = Field(..., max_length=20)
    total_entries_count: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPurchaseEntries(BaseModel):
    upload_id: Union[int, float] = Field(...)
    client_user_id: Union[int, float] = Field(...)
    tax_period: str = Field(..., max_length=10)
    supplier_name: str = Field(..., max_length=255)
    supplier_gstin: str = Field(..., max_length=15)
    invoice_number: str = Field(..., max_length=50)
    invoice_date: str = Field(..., max_length=100)
    taxable_value: Any = Field(...)
    igst: Any = Field(...)
    cgst: Any = Field(...)
    sgst: Any = Field(...)
    total_tax: Any = Field(...)
    itc_eligibility: Optional[str]=None
    confirmation_status: str = Field(..., max_length=20)
    client_remark: Optional[str]=None
    confirmed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPurchaseEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    upload_id: Union[int, float] = Field(...)
    client_user_id: Union[int, float] = Field(...)
    tax_period: str = Field(..., max_length=10)
    supplier_name: str = Field(..., max_length=255)
    supplier_gstin: str = Field(..., max_length=15)
    invoice_number: str = Field(..., max_length=50)
    invoice_date: str = Field(..., max_length=100)
    taxable_value: Any = Field(...)
    igst: Any = Field(...)
    cgst: Any = Field(...)
    sgst: Any = Field(...)
    total_tax: Any = Field(...)
    itc_eligibility: Optional[str]=None
    confirmation_status: str = Field(..., max_length=20)
    client_remark: Optional[str]=None
    confirmed_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInvoices(BaseModel):
    client_user_id: Union[int, float] = Field(...)
    invoice_number: str = Field(..., max_length=50)
    invoice_date: str = Field(..., max_length=100)
    buyer_name: str = Field(..., max_length=255)
    buyer_gstin: Optional[str]=None
    buyer_address: Optional[str]=None
    place_of_supply: Optional[str]=None
    supply_type: str = Field(..., max_length=10)
    total_taxable_value: Any = Field(...)
    total_cgst: Any = Field(...)
    total_sgst: Any = Field(...)
    total_igst: Any = Field(...)
    total_tax: Any = Field(...)
    grand_total: Any = Field(...)
    status: str = Field(..., max_length=20)
    pdf_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInvoicesId(BaseModel):
    id: str = Field(..., max_length=100)
    client_user_id: Union[int, float] = Field(...)
    invoice_number: str = Field(..., max_length=50)
    invoice_date: str = Field(..., max_length=100)
    buyer_name: str = Field(..., max_length=255)
    buyer_gstin: Optional[str]=None
    buyer_address: Optional[str]=None
    place_of_supply: Optional[str]=None
    supply_type: str = Field(..., max_length=10)
    total_taxable_value: Any = Field(...)
    total_cgst: Any = Field(...)
    total_sgst: Any = Field(...)
    total_igst: Any = Field(...)
    total_tax: Any = Field(...)
    grand_total: Any = Field(...)
    status: str = Field(..., max_length=20)
    pdf_url: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInvoiceLineItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_invoice_line_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInvoiceLineItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_invoice_line_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGstr2bUploadsIdQueryParams(BaseModel):
    """Query parameter validation for get_gstr2b_uploads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGstr2bUploadsIdQueryParams(BaseModel):
    """Query parameter validation for delete_gstr2b_uploads_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPurchaseEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_purchase_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePurchaseEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_purchase_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for get_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInvoicesIdQueryParams(BaseModel):
    """Query parameter validation for delete_invoices_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
