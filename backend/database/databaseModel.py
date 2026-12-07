
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    Text,
    Numeric,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    func
)
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.dialects.postgresql import UUID


Base = declarative_base()


# USER MODEL

class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    user_name = Column(String(50), nullable=False)
    user_email = Column(String(100), unique=True, nullable=False, index=True)

    phone_number = Column(String(16), nullable=True)

    # Supabase Auth user UUID
    supabase_uid = Column(
        UUID(as_uuid=False),
        unique=True,
        nullable=True,
        index=True
    )

    # Supabase manages passwords
    hashed_password = Column(String(255), nullable=True)

    role = Column(String(20), default="customer", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    cart = relationship(
        "Cart",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan"
    )

    orders = relationship("Order", back_populates="user")

# CATEGORY MODEL

class Category(Base):
    __tablename__ = "categories"

    category_id = Column(Integer, primary_key=True, index=True)
    category_name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)

    products = relationship("Product", back_populates="category")


# PRODUCT MODEL

class Product(Base):
    __tablename__ = "products"

    product_id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)

    gender = Column(String(20), nullable=True)
    season = Column(String(20), nullable=True)

    category_id = Column(
        Integer,
        ForeignKey("categories.category_id", ondelete="RESTRICT"),
        nullable=False
    )

    is_active = Column(Boolean, default=True, nullable=False)

    category = relationship("Category", back_populates="products")

    variants = relationship(
        "ProductVariant",
        back_populates="product",
        cascade="all, delete-orphan"
    )


# PRODUCT VARIANT MODEL

class ProductVariant(Base):
    __tablename__ = "product_variants"

    variant_id = Column(Integer, primary_key=True, index=True)

    product_id = Column(
        Integer,
        ForeignKey("products.product_id", ondelete="CASCADE"),
        nullable=False
    )

    size = Column(String(10), nullable=False)
    sku = Column(String(50), unique=True, nullable=False)
    stock = Column(Integer, default=0, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "product_id",
            "size",
            name="unique_product_size"
        ),
        CheckConstraint(
            "size IN ('S', 'M', 'L', 'XL', 'XXL', 'XXXL', 'FREE')",
            name="valid_product_size"
        ),
        CheckConstraint("stock >= 0", name="nonnegative_stock"),
        CheckConstraint("price >= 0", name="nonnegative_variant_price"),
    )

    product = relationship("Product", back_populates="variants")

    cart_items = relationship(
        "CartItem",
        back_populates="product_variant"
    )

    order_items = relationship(
        "OrderItem",
        back_populates="product_variant"
    )


# CART MODEL

class Cart(Base):
    __tablename__ = "carts"

    cart_id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    reminder_sent = Column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="cart")

    items = relationship(
        "CartItem",
        back_populates="cart",
        cascade="all, delete-orphan"
    )


# CART ITEM MODEL

class CartItem(Base):
    __tablename__ = "cart_items"

    cart_item_id = Column(Integer, primary_key=True, index=True)

    cart_id = Column(
        Integer,
        ForeignKey("carts.cart_id", ondelete="CASCADE"),
        nullable=False
    )

    variant_id = Column(
        Integer,
        ForeignKey("product_variants.variant_id", ondelete="RESTRICT"),
        nullable=False
    )

    quantity = Column(Integer, default=1, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "cart_id",
            "variant_id",
            name="unique_cart_variant"
        ),
        CheckConstraint("quantity > 0", name="positive_cart_quantity"),
    )

    cart = relationship("Cart", back_populates="items")

    product_variant = relationship(
        "ProductVariant",
        back_populates="cart_items"
    )

# ORDER MODEL

class Order(Base):
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(50), unique=True, nullable=False)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="RESTRICT"),
        nullable=False
    )

    total_amount = Column(Numeric(10, 2), nullable=False)
    status = Column(String(30), default="Pending", nullable=False)
    shipping_address = Column(Text, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    tracking_number = Column(String(100), nullable=True)
    courier_name = Column(String(100), nullable=True)
    expected_delivery_date = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="nonnegative_order_total"),
    )

    user = relationship("User", back_populates="orders")

    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )

    payments = relationship("Payment", back_populates="order")

    tracking_updates = relationship(
        "OrderTracking",
        back_populates="order",
        cascade="all, delete-orphan",
        order_by="OrderTracking.created_at"
    )


# ORDER TRACKING MODEL

class OrderTracking(Base):
    __tablename__ = "order_tracking"

    tracking_id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.order_id", ondelete="CASCADE"),
        nullable=False
    )

    status = Column(String(30), nullable=False)
    description = Column(Text, nullable=False)
    location = Column(String(150), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    order = relationship(
        "Order",
        back_populates="tracking_updates"
    )


# ORDER ITEM MODEL

class OrderItem(Base):
    __tablename__ = "order_items"

    order_item_id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.order_id", ondelete="CASCADE"),
        nullable=False
    )

    variant_id = Column(
        Integer,
        ForeignKey("product_variants.variant_id", ondelete="RESTRICT"),
        nullable=False
    )

    product_name = Column(String(150), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)

    __table_args__ = (
        CheckConstraint("quantity > 0", name="positive_order_quantity"),
        CheckConstraint("unit_price >= 0", name="nonnegative_unit_price"),
    )

    order = relationship("Order", back_populates="items")

    product_variant = relationship(
        "ProductVariant",
        back_populates="order_items"
    )


# PAYMENT MODEL

class Payment(Base):
    __tablename__ = "payments"

    payment_id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.order_id", ondelete="RESTRICT"),
        nullable=False
    )

    gateway = Column(String(30), default="Razorpay", nullable=False)
    gateway_order_id = Column(String(100), unique=True, nullable=False)

    gateway_payment_id = Column(
        String(100),
        unique=True,
        nullable=True
    )

    amount = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(10), default="INR", nullable=False)
    status = Column(String(30), default="Created", nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint("amount >= 0", name="nonnegative_payment_amount"),
    )

    order = relationship("Order", back_populates="payments")


# PASSWORD RESET TOKEN MODEL
# This model will become unnecessary after password reset is fully
# migrated to Supabase Auth. Keeping it temporarily avoids breaking
# existing database references.

class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    token_id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False
    )

    token_hash = Column(String(255), unique=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_used = Column(Boolean, default=False, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
