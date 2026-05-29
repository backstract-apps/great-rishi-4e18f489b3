from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class Gstr2bUploads(Base):
    __tablename__ = "gstr2b_uploads"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ca_user_id = Column(Integer)
    client_user_id = Column(Integer)
    tax_period = Column(String)
    file_url = Column(String, nullable=True)
    parsed_status = Column(String)
    total_entries_count = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class InvoiceLineItems(Base):
    __tablename__ = "invoice_line_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    invoice_id = Column(Integer)
    description = Column(String)
    hsn_sac = Column(String, nullable=True)
    quantity = Column(Float)
    rate = Column(Float)
    tax_slab = Column(Float)
    taxable_amount = Column(Float)
    cgst_amount = Column(Float)
    sgst_amount = Column(Float)
    igst_amount = Column(Float)
    line_total = Column(Float)
    sort_order = Column(Integer)


class Invoices(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, autoincrement=True)
    client_user_id = Column(Integer)
    invoice_number = Column(String)
    invoice_date = Column(String)
    buyer_name = Column(String)
    buyer_gstin = Column(String, nullable=True)
    buyer_address = Column(String, nullable=True)
    place_of_supply = Column(String, nullable=True)
    supply_type = Column(String)
    total_taxable_value = Column(Float)
    total_cgst = Column(Float)
    total_sgst = Column(Float)
    total_igst = Column(Float)
    total_tax = Column(Float)
    grand_total = Column(Float)
    status = Column(String)
    pdf_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    title = Column(String)
    body = Column(String)
    notification_type = Column(String)
    related_entity_type = Column(String, nullable=True)
    related_entity_id = Column(Integer, nullable=True)
    is_read = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    read_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Profiles(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    business_name = Column(String, nullable=True)
    gstin = Column(String, nullable=True)
    state_code = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    ca_user_id = Column(Integer, nullable=True)


class PurchaseEntries(Base):
    __tablename__ = "purchase_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    upload_id = Column(Integer)
    client_user_id = Column(Integer)
    tax_period = Column(String)
    supplier_name = Column(String)
    supplier_gstin = Column(String)
    invoice_number = Column(String)
    invoice_date = Column(String)
    taxable_value = Column(Float)
    igst = Column(Float)
    cgst = Column(Float)
    sgst = Column(Float)
    total_tax = Column(Float)
    itc_eligibility = Column(String, nullable=True)
    confirmation_status = Column(String)
    client_remark = Column(String, nullable=True)
    confirmed_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


