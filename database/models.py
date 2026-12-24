
from datetime import datetime

from sqlalchemy import (
    String,
    Integer,
    Numeric,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    func,
    text,
)

from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)


# Base Class
class Base(DeclarativeBase):
    pass


# =========================
# 1. Customers Table
# =========================

class Customer(Base):

    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(120), nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )

    phone: Mapped[str | None] = mapped_column(
        String(30), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    # Relationships
    orders: Mapped[list["Order"]] = relationship(
        back_populates="customer"
    )


# =========================
# 2. Products Table
# =========================

class Product(Base):

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    sku: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(200), nullable=False, index=True
    )

    description: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    price: Mapped[float] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    stock: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0,
        server_default=text("0")
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True,
        server_default=text("true")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint("price >= 0", name="check_product_price"),
        CheckConstraint("stock >= 0", name="check_product_stock"),
    )

    # Relationships
    order_items: Mapped[list["OrderItem"]] = relationship(
        back_populates="product"
    )


# =========================
# 3. Orders Table
# =========================

class Order(Base):

    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    order_number: Mapped[str] = mapped_column(
        String(30), unique=True, nullable=False, index=True
    )

    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id", ondelete="RESTRICT"),
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="pending",
        server_default=text("'pending'")
    )

    total: Mapped[float] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    shipping_address: Mapped[str] = mapped_column(
        String(500), nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'processing', 'shipped', 'delivered', 'cancelled')",
            name="check_order_status"
        ),
        CheckConstraint("total >= 0", name="check_order_total"),
    )

    # Relationships
    customer: Mapped["Customer"] = relationship(
        back_populates="orders"
    )

    items: Mapped[list["OrderItem"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan"
    )

    refund_requests: Mapped[list["RefundRequest"]] = relationship(
        back_populates="order",
        cascade="all, delete-orphan"
    )


# =========================
# 4. Order Items Table
# =========================

class OrderItem(Base):

    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False
    )

    quantity: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    unit_price: Mapped[float] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "order_id",
            "product_id",
            name="unique_order_product"
        ),
        CheckConstraint("quantity > 0", name="check_item_quantity"),
        CheckConstraint("unit_price >= 0", name="check_item_price"),
    )

    # Relationships
    order: Mapped["Order"] = relationship(
        back_populates="items"
    )

    product: Mapped["Product"] = relationship(
        back_populates="order_items"
    )


# =========================
# 5. Refund Requests Table
# =========================

class RefundRequest(Base):

    __tablename__ = "refund_requests"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False
    )

    reason: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="pending",
        server_default=text("'pending'")
    )

    requested_amount: Mapped[float] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'approved', 'rejected', 'completed')",
            name="check_refund_status"
        ),
        CheckConstraint(
            "requested_amount >= 0",
            name="check_refund_amount"
        ),
    )

    # Relationships
    order: Mapped["Order"] = relationship(
        back_populates="refund_requests"
    )
