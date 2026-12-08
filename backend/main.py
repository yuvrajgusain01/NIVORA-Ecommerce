
import os
import uuid
import hmac
import hashlib
import json

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import List
from urllib.parse import urlencode
from pathlib import Path

from fastapi import (
    FastAPI,
    status,
    HTTPException,
    Depends,
    Request
)
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from razorpay.errors import SignatureVerificationError

from ecommerce_02.backend.database.dbConfig import engine, get_db
from ecommerce_02.backend.tasks.email_tasks import (send_order_confirmation_email_task,send_welcome_email_task)
from ecommerce_02.backend.database.databaseModel import (
    Base,
    User,
    Category,
    Product,
    ProductVariant,
    Cart,
    CartItem,
    Order,
    OrderItem,
    OrderTracking,
    Payment,
    PasswordResetToken
)

from ecommerce_02.backend.PydanticModel.pydanticUser import (
    UserCreate,
    UserLogin,
    UserResponse,
    TokenResponse,
    RefreshTokenRequest
)

from ecommerce_02.backend.PydanticModel.pydanticCategory import (
    CategoryCreate,
    CategoryResponse
)

from ecommerce_02.backend.PydanticModel.pydanticProduct import (
    ProductCreate,
    ProductResponse,
    ProductVariantCreate,
    ProductVariantResponse
)

from ecommerce_02.backend.PydanticModel.pydanticCart import (
    CartItemCreate,
    CartItemUpdate,
    CartItemResponse,
    CartResponse
)

from ecommerce_02.backend.PydanticModel.pydanticOrder import (
    OrderCreate,
    OrderItemResponse,
    OrderResponse,
    OrderStatusUpdate
)

from ecommerce_02.backend.PydanticModel.pydanticPayment import (
    PaymentCreate,
    PaymentResponse,
    PaymentVerify
)

from ecommerce_02.backend.PydanticModel.pydanticPassword import (
    ForgotPasswordRequest,
    ResetPasswordRequest
)

from ecommerce_02.backend.passwordResetUtils import (
    generate_reset_token,
    hash_reset_token
)

from ecommerce_02.backend.emailService import send_reset_email

from ecommerce_02.backend.authFiles.authUtils import hash_password
from ecommerce_02.backend.authFiles.authUtils import verify_password

from ecommerce_02.backend.authFiles.auth import (
    get_current_user,
    get_current_admin
)

from ecommerce_02.backend.authFiles.supabaseClient import (
    get_supabase_client
)

from ecommerce_02.backend.paymentConfig import (
    client,
    RAZORPAY_KEY_ID
)


app = FastAPI(title="Ecommerce API")


# STATIC FILES
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)

# CORS

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


Base.metadata.create_all(engine)


# AUTHENTICATION - SUPABASE

@app.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(user_data: UserCreate,db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(
        User.user_email == user_data.user_email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="User already exists"
        )

    supabase = get_supabase_client()

    try:
        # Register user in Supabase Auth
        response = supabase.auth.sign_up({
            "email": user_data.user_email,
            "password": user_data.password,
            "options": {
                "data": {
                "user_name": user_data.user_name,
                "phone_number": user_data.phone_number
            }
            }
        })

        if not response or not response.user:
            raise HTTPException(
                status_code=400,
                detail="Supabase registration failed"
            )

        identities = response.user.identities

        if identities is not None and len(identities) == 0:
            raise HTTPException(
                status_code=409,
                detail="An account with this email already exists"
            )

        # Create user profile in PostgreSQL
        new_user = User(
            user_name=user_data.user_name,
            user_email=user_data.user_email,
            supabase_uid=str(response.user.id),
            hashed_password=None,
            role="customer",
            is_active=True
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        # Queue welcome email using Celery
        try:
            send_welcome_email_task.delay(
                to_email=new_user.user_email,
                user_name=new_user.user_name
            )

            print(
                f"Welcome email queued for: {new_user.user_email}"
            )

        except Exception as email_error:
            print(
                "WELCOME EMAIL QUEUE ERROR:",
                str(email_error)
            )

        return new_user

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="User already exists"
        )

    except Exception as e:
        db.rollback()

        print("REGISTER ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Failed to register user"
        )



# LOGIN
@app.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)
def login_user(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    existing_user = db.query(User).filter(
        User.user_email == user_data.user_email
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not existing_user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account has been deactivated"
        )

    supabase = get_supabase_client()

    # USER ALREADY LINKED WITH SUPABASE
    if existing_user.supabase_uid:

        try:
            response = supabase.auth.sign_in_with_password({
                "email": user_data.user_email,
                "password": user_data.password
            })

            if not response or not response.session:
                raise HTTPException(
                    status_code=401,
                    detail="Email verification may be required"
                )

            if str(response.user.id) != str(existing_user.supabase_uid):
                raise HTTPException(
                    status_code=401,
                    detail="Authentication account mismatch"
                )

        except HTTPException:
            raise

        except Exception:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )


    # EXISTING USER

    else:

        if not existing_user.hashed_password:
            raise HTTPException(
                status_code=401,
                detail="Please reset your password"
            )

        if not verify_password(
            user_data.password,
            existing_user.hashed_password
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        # Try signing in to Supabase first.
        try:
            response = supabase.auth.sign_in_with_password({
                "email": user_data.user_email,
                "password": user_data.password
            })

            if not response or not response.session:
                raise HTTPException(
                    status_code=403,
                    detail="Please verify your email before logging in"
                )

            existing_user.supabase_uid = str(response.user.id)
            existing_user.hashed_password = None

            db.commit()
            db.refresh(existing_user)

        except HTTPException:
            raise

        except Exception:

            # Existing PostgreSQL password was verified.
            # Create a Supabase Auth account for this user.
            try:
                signup_response = supabase.auth.sign_up({
                    "email": user_data.user_email,
                    "password": user_data.password,
                    "options": {
                        "data": {
                            "user_name": existing_user.user_name
                        }
                    }
                })

                if not signup_response or not signup_response.user:
                    raise HTTPException(
                        status_code=400,
                        detail="Unable to migrate account"
                    )

                identities = signup_response.user.identities

                if identities is not None and len(identities) == 0:
                    raise HTTPException(
                        status_code=409,
                        detail=(
                            "A Supabase account already exists. "
                            "Reset your Supabase password before migrating."
                        )
                    )

                existing_user.supabase_uid = str(
                    signup_response.user.id
                )

                existing_user.hashed_password = None

                db.commit()
                db.refresh(existing_user)

                if not signup_response.session:
                    raise HTTPException(
                        status_code=403,
                        detail=(
                            "Account migration started. "
                            "Verify your email before logging in."
                        )
                    )

                response = signup_response

            except HTTPException:
                raise

            except Exception as e:
                db.rollback()
                print("ACCOUNT MIGRATION ERROR:", str(e))

                raise HTTPException(
                    status_code=400,
                    detail="Account migration failed"
                )
    # RETURN SUPABASE TOKENS

    if not response.session:
        raise HTTPException(
            status_code=403,
            detail="Please verify your email before logging in"
        )

    return {
        "access_token": response.session.access_token,
        "refresh_token": response.session.refresh_token,
        "token_type": "bearer"
    }

# REFRESH TOKEN
@app.post("/refresh-token")
def refresh_access_token(request: RefreshTokenRequest):
    supabase = get_supabase_client()

    try:
        response = supabase.auth.refresh_session(
            request.refresh_token
        )

        if not response or not response.session:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired refresh token"
            )

        return {
            "access_token": response.session.access_token,
            "refresh_token": response.session.refresh_token,
            "token_type": "bearer"
        }

    except HTTPException:
        raise

    except Exception as e:
        print("REFRESH TOKEN ERROR:", str(e))

        raise HTTPException(
            status_code=401,
            detail="Unable to refresh session. Please login again."
        )


# CURRENT USER
@app.get(
    "/me",
    response_model=UserResponse
)
def get_me(
    current_user: User = Depends(get_current_user)
):
    return current_user


# CATEGORY ENDPOINTS
@app.post(
    "/categories",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED
)
def categories(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    existing_category = db.query(Category).filter(
        Category.category_name == category_data.category_name
    ).first()

    if existing_category:
        raise HTTPException(
            status_code=400,
            detail="Category already exists"
        )

    new_category = Category(
        category_name=category_data.category_name,
        description=category_data.description
    )

    try:
        db.add(new_category)
        db.commit()
        db.refresh(new_category)

        return new_category

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to create category"
        )


@app.get(
    "/categories",
    response_model=List[CategoryResponse],
    status_code=status.HTTP_200_OK
)
def get_categories(
    db: Session = Depends(get_db)
):
    return db.query(Category).all()


@app.get(
    "/categories/{category_id}",
    response_model=CategoryResponse,
    status_code=status.HTTP_200_OK
)
def get_category(
    category_id: int,
    db: Session = Depends(get_db)
):
    category = db.query(Category).filter(
        Category.category_id == category_id
    ).first()

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    return category


@app.put("/categories/{category_id}")
def update_category(
    category_id: int,
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    category = db.query(Category).filter(
        Category.category_id == category_id
    ).first()

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    existing_category = db.query(Category).filter(
        func.lower(Category.category_name)
        == category_data.category_name.lower(),
        Category.category_id != category_id
    ).first()

    if existing_category:
        raise HTTPException(
            status_code=400,
            detail="Category name already exists"
        )

    try:
        category.category_name = category_data.category_name
        category.description = category_data.description

        db.commit()
        db.refresh(category)

        return category

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update category"
        )


@app.delete("/categories/{category_id}")
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    category = db.query(Category).filter(
        Category.category_id == category_id
    ).first()

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    products = db.query(Product).filter(
        Product.category_id == category_id
    ).first()

    if products:
        raise HTTPException(
            status_code=409,
            detail=(
                "Cannot delete category because products "
                "are associated with it"
            )
        )

    try:
        db.delete(category)
        db.commit()

        return {
            "message": "Category deleted successfully"
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to delete category"
        )

# PRODUCT AND PRODUCT VARIANT ENDPOINTS
@app.post(
    "/products",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    category = db.query(Category).filter(
        Category.category_id == product_data.category_id
    ).first()

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    new_product = Product(
        product_name=product_data.product_name,
        description=product_data.description,
        image_url=product_data.image_url,
        gender=product_data.gender,
        season=product_data.season,
        category_id=product_data.category_id
    )

    try:
        db.add(new_product)
        db.commit()
        db.refresh(new_product)

        return new_product

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to create product"
        )
@app.post(
    "/products/{product_id}/variants",
    response_model=ProductVariantResponse,
    status_code=status.HTTP_201_CREATED
)
def create_product_variant(
    product_id: int,
    variant_data: ProductVariantCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    product = db.query(Product).filter(
        Product.product_id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    new_variant = ProductVariant(
        product_id=product_id,
        size=variant_data.size,
        sku=variant_data.sku,
        stock=variant_data.stock,
        price=variant_data.price
    )

    try:
        db.add(new_variant)
        db.commit()
        db.refresh(new_variant)

        return new_variant

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="SKU already exists or this product already has this size"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to create product variant"
        )



@app.get("/products", response_model=list[ProductResponse])
def get_products(
    gender: str | None = None,
    season: str | None = None,
    category: str | None = None,
    search: str | None = None,
    sort: str = "default",
    page: int = 1,
    db: Session = Depends(get_db)
):
    query = (
        db.query(Product)
        .options(selectinload(Product.variants))
        .filter(Product.is_active.is_(True))
    )

    if gender:
        query = query.filter(Product.gender.ilike(gender))

    if season:
        query = query.filter(Product.season.ilike(season))

    if category:
        query = query.join(Product.category).filter(
            Category.category_name.ilike(category)
        )

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Product.product_name.ilike(term),
                Product.description.ilike(term)
            )
        )

    min_price = (
        db.query(func.min(ProductVariant.price))
        .filter(
            ProductVariant.product_id == Product.product_id
        )
        .correlate(Product)
        .scalar_subquery()
    )

    if sort == "name":
        query = query.order_by(Product.product_name.asc())

    elif sort == "price_asc":
        query = query.order_by(min_price.asc().nullslast())

    elif sort == "price_desc":
        query = query.order_by(min_price.desc().nullslast())

    else:
        query = query.order_by(Product.product_id.asc())

    page = max(page, 1)
    limit = 12

    products = (
        query
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return products


@app.get("/products/count")
def get_products_count(
    gender: str | None = None,
    season: str | None = None,
    category: str | None = None,
    search: str | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Product).filter(
        Product.is_active.is_(True)
    )

    if gender:
        query = query.filter(Product.gender.ilike(gender))

    if season:
        query = query.filter(Product.season.ilike(season))

    if category:
        query = query.join(Product.category).filter(
            Category.category_name.ilike(category)
        )

    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Product.product_name.ilike(term),
                Product.description.ilike(term)
            )
        )

    return query.count()


@app.get(
    "/products/{product_id}",
    response_model=ProductResponse
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(
        Product.product_id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


@app.put(
    "/products/{product_id}",
    response_model=ProductResponse
)
def update_product(
    product_id: int,
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    product = db.query(Product).filter(
        Product.product_id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    category = db.query(Category).filter(
        Category.category_id == product_data.category_id
    ).first()

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    try:
        product.product_name = product_data.product_name
        product.description = product_data.description
        product.image_url = product_data.image_url
        product.gender = product_data.gender
        product.season = product_data.season
        product.category_id = product_data.category_id

        db.commit()
        db.refresh(product)

        return product

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update product"
        )


@app.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    product = db.query(Product).filter(
        Product.product_id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    try:
        db.delete(product)
        db.commit()

        return {
            "message": "Product deleted successfully"
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to delete product"
        )


@app.get(
    "/products/{product_id}/variants",
    response_model=list[ProductVariantResponse],
    status_code=status.HTTP_200_OK
)
def get_product_variants(
    product_id: int,
    db: Session = Depends(get_db)
):
    product = db.query(Product).filter(
        Product.product_id == product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return db.query(ProductVariant).filter(
        ProductVariant.product_id == product_id
    ).all()


@app.get(
    "/variants/{variant_id}",
    response_model=ProductVariantResponse
)
def get_variant(
    variant_id: int,
    db: Session = Depends(get_db)
):
    variant = db.query(ProductVariant).filter(
        ProductVariant.variant_id == variant_id
    ).first()

    if not variant:
        raise HTTPException(
            status_code=404,
            detail="Product variant not found"
        )

    return variant


@app.delete("/variants/{variant_id}")
def delete_variant(
    variant_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    variant = db.query(ProductVariant).filter(
        ProductVariant.variant_id == variant_id
    ).first()

    if not variant:
        raise HTTPException(
            status_code=404,
            detail="Product variant not found"
        )

    try:
        db.delete(variant)
        db.commit()

        return {
            "message": "Product variant deleted successfully"
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail=(
                "Cannot delete variant because it is referenced "
                "by cart or order items"
            )
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to delete product variant"
        )


# CART ENDPOINTS
@app.get(
    "/cart",
    response_model=CartResponse,
    status_code=status.HTTP_200_OK
)
def get_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart = db.query(Cart).filter(
        Cart.user_id == current_user.user_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    cart_items = (
        db.query(CartItem, ProductVariant, Product)
        .join(
            ProductVariant,
            CartItem.variant_id == ProductVariant.variant_id
        )
        .join(
            Product,
            ProductVariant.product_id == Product.product_id
        )
        .filter(CartItem.cart_id == cart.cart_id)
        .all()
    )

    items = []

    for cart_item, variant, product in cart_items:
        items.append({
            "cart_item_id": cart_item.cart_item_id,
            "cart_id": cart_item.cart_id,
            "variant_id": variant.variant_id,
            "quantity": cart_item.quantity,
            "product_name": product.product_name,
            "image_url": product.image_url,
            "size": variant.size,
            "price": float(variant.price)
        })

    return {
        "cart_id": cart.cart_id,
        "user_id": cart.user_id,
        "created_at": cart.created_at,
        "updated_at": cart.updated_at,
        "items": items
    }


@app.post(
    "/cart/items",
    response_model=CartItemResponse,
    status_code=status.HTTP_201_CREATED
)
def add_to_cart(
    item_data: CartItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        variant = db.query(ProductVariant).filter(
            ProductVariant.variant_id == item_data.variant_id
        ).first()

        if not variant:
            raise HTTPException(
                status_code=404,
                detail="Product variant not found"
            )

        if not variant.product.is_active:
            raise HTTPException(
                status_code=400,
                detail="Product is not available"
            )

        if item_data.quantity > variant.stock:
            raise HTTPException(
                status_code=400,
                detail="Insufficient stock"
            )

        cart = db.query(Cart).filter(
            Cart.user_id == current_user.user_id
        ).first()

        if not cart:
            cart = Cart(user_id=current_user.user_id)
            db.add(cart)
            db.flush()

        cart_item = db.query(CartItem).filter(
            CartItem.cart_id == cart.cart_id,
            CartItem.variant_id == item_data.variant_id
        ).first()

        if cart_item:
            new_quantity = cart_item.quantity + item_data.quantity

            if new_quantity > variant.stock:
                raise HTTPException(
                    status_code=400,
                    detail="Requested quantity exceeds available stock"
                )

            cart_item.quantity = new_quantity

        else:
            cart_item = CartItem(
                cart_id=cart.cart_id,
                variant_id=item_data.variant_id,
                quantity=item_data.quantity
            )
            db.add(cart_item)

        cart.updated_at = func.now()
        cart.reminder_sent = False

        db.commit()
        db.refresh(cart_item)

        result = (
            db.query(CartItem, ProductVariant, Product)
            .join(
                ProductVariant,
                CartItem.variant_id == ProductVariant.variant_id
            )
            .join(
                Product,
                ProductVariant.product_id == Product.product_id
            )
            .filter(
                CartItem.cart_item_id == cart_item.cart_item_id
            )
            .first()
        )

        cart_item, variant, product = result

        return {
            "cart_item_id": cart_item.cart_item_id,
            "cart_id": cart_item.cart_id,
            "variant_id": variant.variant_id,
            "quantity": cart_item.quantity,
            "product_name": product.product_name,
            "image_url": product.image_url,
            "size": variant.size,
            "price": float(variant.price)
        }

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Database constraint failed"
        )

    except Exception as e:
        db.rollback()
        print("ADD TO CART ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Failed to add item to cart"
        )


@app.put(
    "/cart/items/{item_id}",
    response_model=CartItemResponse,
    status_code=status.HTTP_200_OK
)
def update_cart_item(
    item_id: int,
    item_data: CartItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        cart_item = db.query(CartItem).join(Cart).filter(
            CartItem.cart_item_id == item_id,
            Cart.user_id == current_user.user_id
        ).first()

        if not cart_item:
            raise HTTPException(
                status_code=404,
                detail="Cart item not found"
            )

        variant = db.query(ProductVariant).filter(
            ProductVariant.variant_id == cart_item.variant_id
        ).first()

        if not variant:
            raise HTTPException(
                status_code=404,
                detail="Product variant not found"
            )

        product = db.query(Product).filter(
            Product.product_id == variant.product_id
        ).first()

        if not product or not product.is_active:
            raise HTTPException(
                status_code=400,
                detail="Product is not available"
            )

        if item_data.quantity < 1:
            raise HTTPException(
                status_code=400,
                detail="Quantity must be at least 1"
            )

        if item_data.quantity > variant.stock:
            raise HTTPException(
                status_code=400,
                detail="Requested quantity exceeds available stock"
            )

        cart = db.query(Cart).filter(
            Cart.cart_id == cart_item.cart_id,
            Cart.user_id == current_user.user_id
        ).first()

        cart_item.quantity = item_data.quantity

        if cart:
            cart.reminder_sent = False
            cart.updated_at = func.now()

        db.commit()

        result = (
            db.query(CartItem, ProductVariant, Product)
            .join(
                ProductVariant,
                CartItem.variant_id == ProductVariant.variant_id
            )
            .join(
                Product,
                ProductVariant.product_id == Product.product_id
            )
            .filter(
                CartItem.cart_item_id == item_id
            )
            .first()
        )

        if not result:
            raise HTTPException(
                status_code=404,
                detail="Updated cart item not found"
            )

        cart_item, variant, product = result

        return {
            "cart_item_id": cart_item.cart_item_id,
            "cart_id": cart_item.cart_id,
            "variant_id": variant.variant_id,
            "quantity": cart_item.quantity,
            "product_name": product.product_name,
            "image_url": product.image_url,
            "size": variant.size,
            "price": float(variant.price)
        }

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Database constraint failed"
        )

    except Exception as e:
        db.rollback()
        print("UPDATE CART ITEM ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Failed to update cart item"
        )


@app.delete("/cart/items/{item_id}")
def remove_cart_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_item = db.query(CartItem).join(Cart).filter(
        CartItem.cart_item_id == item_id,
        Cart.user_id == current_user.user_id
    ).first()

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    try:
        cart = cart_item.cart

        db.delete(cart_item)
        cart.reminder_sent = False

        db.commit()

        return {
            "message": "Cart item removed successfully"
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to remove cart item"
        )


@app.delete("/cart")
def clear_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart = db.query(Cart).filter(
        Cart.user_id == current_user.user_id
    ).first()

    if not cart:
        raise HTTPException(
            status_code=404,
            detail="Cart not found"
        )

    try:
        cart.items.clear()
        cart.reminder_sent = False

        db.commit()

        return {
            "message": "Cart cleared successfully"
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to clear cart"
        )


@app.get("/admin/dashboard")
def get_admin_dashboard(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    try:
        # 1. Total revenue from successful payments only
        total_revenue = db.query(
            func.coalesce(func.sum(Payment.amount), 0)
        ).filter(
            Payment.status == "Paid"
        ).scalar()

        # 2. Total orders
        total_orders = db.query(Order).count()

        # 3. Pending orders
        pending_orders = db.query(Order).filter(
            Order.status == "Pending"
        ).count()

        # 4. Total customers
        total_customers = db.query(User).filter(
            User.role == "customer"
        ).count()

        # 5. Active products
        total_products = db.query(Product).filter(
            Product.is_active.is_(True)
        ).count()

        # 6. Low-stock variants (5 or fewer units)
        low_stock_query = (
            db.query(ProductVariant, Product.product_name)
            .join(Product)
            .filter(
                Product.is_active.is_(True),
                ProductVariant.stock <= 5
            )
            .order_by(ProductVariant.stock.asc())
        )

        low_stock_count = low_stock_query.count()

        low_stock_items = low_stock_query.limit(10).all()

        low_stock_products = [
            {
                "variant_id": variant.variant_id,
                "product_name": product_name,
                "size": variant.size,
                "stock": variant.stock
            }
            for variant, product_name in low_stock_items
        ]

        # 7. Recent orders
        recent_order_rows = (
            db.query(Order, User)
            .join(User, Order.user_id == User.user_id)
            .order_by(Order.created_at.desc())
            .limit(8)
            .all()
        )

        recent_orders = [
            {
                "order_id": order.order_id,
                "order_number": order.order_number,
                "customer_name": user.user_name,
                "customer_email": user.user_email,
                "total_amount": float(order.total_amount),
                "status": order.status,
                "created_at": order.created_at.isoformat()
            }
            for order, user in recent_order_rows
        ]

        # 8. Monthly paid sales for the last 6 calendar months
        now = datetime.now(timezone.utc)

        current_month = now.replace(
            day=1,
            hour=0,
            minute=0,
            second=0,
            microsecond=0
        )

        months = [current_month]

        for _ in range(5):
            previous_month = (
                months[-1] - timedelta(days=1)
            ).replace(day=1)

            months.append(previous_month)

        months.reverse()
        start_date = months[0]

        monthly_rows = (
            db.query(
                func.date_trunc(
                    "month", Payment.created_at
                ).label("month"),
                func.sum(Payment.amount).label("revenue")
            )
            .filter(
                Payment.status == "Paid",
                Payment.created_at >= start_date
            )
            .group_by(
                func.date_trunc("month", Payment.created_at)
            )
            .order_by(
                func.date_trunc("month", Payment.created_at)
            )
            .all()
        )

        monthly_revenue_map = {
            row.month.strftime("%Y-%m"): float(row.revenue or 0)
            for row in monthly_rows
        }

        monthly_sales = [
            {
                "month": month.strftime("%b %Y"),
                "revenue": monthly_revenue_map.get(
                    month.strftime("%Y-%m"), 0
                )
            }
            for month in months
        ]

        return {
            "total_revenue": float(total_revenue or 0),
            "total_orders": total_orders,
            "pending_orders": pending_orders,
            "total_customers": total_customers,
            "total_products": total_products,
            "low_stock_count": low_stock_count,
            "low_stock_products": low_stock_products,
            "recent_orders": recent_orders,
            "monthly_sales": monthly_sales
        }

    except Exception as e:
        print("ADMIN DASHBOARD ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Failed to load admin dashboard"
        )



# ORDER ENDPOINTS
@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED
)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        cart = db.query(Cart).filter(
            Cart.user_id == current_user.user_id
        ).with_for_update().first()

        if not cart:
            raise HTTPException(status_code=404, detail="Cart not found")

        if not cart.items:
            raise HTTPException(status_code=400, detail="Cart is empty")

        total_amount = Decimal("0.00")
        order_items_data = []

        for cart_item in cart.items:
            variant = db.query(ProductVariant).filter(
                ProductVariant.variant_id == cart_item.variant_id
            ).with_for_update().first()

            if not variant:
                raise HTTPException(
                    status_code=404,
                    detail="Product variant not found"
                )

            if not variant.product.is_active:
                raise HTTPException(
                    status_code=400,
                    detail=f"{variant.product.product_name} is unavailable"
                )

            if cart_item.quantity > variant.stock:
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient stock for {variant.product.product_name}"
                )

            item_total = variant.price * cart_item.quantity
            total_amount += item_total

            order_items_data.append({
                "variant": variant,
                "product_name": variant.product.product_name,
                "quantity": cart_item.quantity,
                "unit_price": variant.price
            })

        order = Order(
            order_number=f"ORD-{uuid.uuid4().hex[:12].upper()}",
            user_id=current_user.user_id,
            total_amount=total_amount,
            shipping_address=order_data.shipping_address,
            status="Pending"
        )

        db.add(order)
        db.flush()

        for item in order_items_data:
            order_item = OrderItem(
                order_id=order.order_id,
                variant_id=item["variant"].variant_id,
                product_name=item["product_name"],
                quantity=item["quantity"],
                unit_price=item["unit_price"]
            )

            db.add(order_item)
            item["variant"].stock -= item["quantity"]

        cart.items.clear()
        cart.reminder_sent = False

        # Save order in PostgreSQL first
        db.commit()
        db.refresh(order)

        # Queue confirmation email in Celery
        try:
            send_order_confirmation_email_task.delay(
                to_email=current_user.user_email,
                user_name=current_user.user_name,
                order_number=order.order_number,
                total_amount=float(order.total_amount)
            )
            print(f"Order confirmation email queued: {order.order_number}")

        except Exception as email_error:
            print(f"EMAIL TASK QUEUE ERROR: {email_error}")

        return order

    except HTTPException:
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Database constraint failed"
        )

    except Exception as e:
        db.rollback()
        print("CREATE ORDER ERROR:", str(e))
        raise HTTPException(
            status_code=500,
            detail="Failed to create order"
        )


@app.get(
    "/orders",
    response_model=list[OrderResponse],
    status_code=status.HTTP_200_OK
)
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(Order).filter(
        Order.user_id == current_user.user_id
    ).order_by(Order.created_at.desc()).all()


@app.get(
    "/orders/{order_id}",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK
)
def get_order_details(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.order_id == order_id,
        Order.user_id == current_user.user_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


@app.put("/orders/{order_id}/cancel")
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        order = db.query(Order).filter(
            Order.order_id == order_id,
            Order.user_id == current_user.user_id
        ).with_for_update().first()

        if not order:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        if order.status != "Pending":
            raise HTTPException(
                status_code=400,
                detail="Only pending orders can be cancelled"
            )

        for item in order.items:
            variant = db.query(ProductVariant).filter(
                ProductVariant.variant_id == item.variant_id
            ).with_for_update().first()

            if variant:
                variant.stock += item.quantity

        order.status = "Cancelled"

        db.commit()

        return {
            "message": "Order cancelled successfully",
            "order_id": order.order_id,
            "status": order.status
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to cancel order"
        )


@app.get(
    "/admin/orders",
    response_model=list[OrderResponse],
    status_code=status.HTTP_200_OK
)
def get_all_orders(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    return db.query(Order).order_by(
        Order.created_at.desc()
    ).all()


@app.put(
    "/admin/orders/{order_id}/status",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK
)
def update_order_status(
    order_id: int,
    status_data: OrderStatusUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    order = db.query(Order).filter(
        Order.order_id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status in ["Cancelled", "Delivered"]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot update a {order.status.lower()} order"
        )

    try:
        order.status = status_data.status

        if status_data.tracking_number is not None:
            order.tracking_number = status_data.tracking_number

        if status_data.courier_name is not None:
            order.courier_name = status_data.courier_name

        if status_data.expected_delivery_date is not None:
            order.expected_delivery_date = (
                status_data.expected_delivery_date
            )

        tracking_update = OrderTracking(
            order_id=order.order_id,
            status=status_data.status,
            description=status_data.description,
            location=status_data.location
        )

        db.add(tracking_update)

        db.commit()
        db.refresh(order)

        return order

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update order status"
        )



# PAYMENT ENDPOINTS
@app.post("/payments/create-order")
def create_payment_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        order = db.query(Order).filter(
            Order.order_id == order_id,
            Order.user_id == current_user.user_id
        ).first()

        if not order:
            raise HTTPException(
                status_code=404,
                detail="Order not found"
            )

        if order.status != "Pending":
            raise HTTPException(
                status_code=400,
                detail="Order is not available for payment"
            )

        amount_in_paise = int(order.total_amount * 100)

        razorpay_order = client.order.create({
            "amount": amount_in_paise,
            "currency": "INR",
            "receipt": order.order_number
        })

        payment = Payment(
            order_id=order.order_id,
            gateway="Razorpay",
            gateway_order_id=razorpay_order["id"],
            amount=order.total_amount,
            currency="INR",
            status="Created"
        )

        db.add(payment)
        db.commit()
        db.refresh(payment)

        return {
            "message": "Payment order created successfully",
            "payment_id": payment.payment_id,
            "razorpay_order_id": razorpay_order["id"],
            "amount": amount_in_paise,
            "currency": "INR",
            "razorpay_key_id": RAZORPAY_KEY_ID
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to create payment order"
        )


@app.post("/payments/verify")
def verify_payment(
    payment_data: PaymentVerify,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        payment = db.query(Payment).join(Order).filter(
            Payment.gateway_order_id == payment_data.razorpay_order_id,
            Order.user_id == current_user.user_id
        ).with_for_update().first()

        if not payment:
            raise HTTPException(
                status_code=404,
                detail="Payment record not found"
            )

        # Only Created or Paid payments can be verified here.
        if payment.status not in ["Created", "Paid"]:
            raise HTTPException(
                status_code=400,
                detail=f"Payment cannot be verified. Current status: {payment.status}"
            )

        # Verify Razorpay signature
        client.utility.verify_payment_signature({
            "razorpay_order_id": payment_data.razorpay_order_id,
            "razorpay_payment_id": payment_data.razorpay_payment_id,
            "razorpay_signature": payment_data.razorpay_signature
        })

        # Fetch actual payment details from Razorpay
        razorpay_payment = client.payment.fetch(
            payment_data.razorpay_payment_id
        )

        if razorpay_payment["order_id"] != payment_data.razorpay_order_id:
            raise HTTPException(
                status_code=400,
                detail="Payment order mismatch"
            )

        if razorpay_payment["amount"] != int(payment.amount * 100):
            raise HTTPException(
                status_code=400,
                detail="Payment amount mismatch"
            )

        if razorpay_payment["currency"] != payment.currency:
            raise HTTPException(
                status_code=400,
                detail="Payment currency mismatch"
            )

        # Payment must actually be captured
        if razorpay_payment["status"] != "captured":
            if payment.status == "Paid":
                raise HTTPException(
                    status_code=400,
                    detail="Payment status mismatch"
                )

            if razorpay_payment["status"] == "authorized":
                payment.status = "Authorized"
            else:
                payment.status = "Failed"

            payment.gateway_payment_id = payment_data.razorpay_payment_id

            db.commit()

            return {
                "message": "Payment verification completed",
                "payment_status": payment.status,
                "order_status": payment.order.status
            }

        # Prevent a different payment ID from replacing an existing one
        if (
            payment.gateway_payment_id
            and payment.gateway_payment_id != payment_data.razorpay_payment_id
        ):
            raise HTTPException(
                status_code=400,
                detail="Payment ID mismatch"
            )

        # Webhook may have already marked this payment as Paid
        if payment.status == "Paid":

            # Ensure order status is consistent
            payment.order.status = "Confirmed"

            # Avoid duplicate tracking entries
            existing_tracking = db.query(OrderTracking).filter(
                OrderTracking.order_id == payment.order.order_id,
                OrderTracking.status == "Confirmed"
            ).first()

            if not existing_tracking:
                tracking_update = OrderTracking(
                    order_id=payment.order.order_id,
                    status="Confirmed",
                    description=(
                        "Your payment was successful and your order is confirmed."
                    ),
                    location="NIVORA"
                )
                db.add(tracking_update)

            db.commit()

            return {
                "message": "Payment already verified successfully",
                "payment_status": "Paid",
                "order_status": "Confirmed"
            }

        # First successful verification
        payment.gateway_payment_id = payment_data.razorpay_payment_id
        payment.status = "Paid"
        payment.order.status = "Confirmed"

        tracking_update = OrderTracking(
            order_id=payment.order.order_id,
            status="Confirmed",
            description=(
                "Your payment was successful and your order is confirmed."
            ),
            location="NIVORA"
        )

        db.add(tracking_update)

        db.commit()

        return {
            "message": "Payment verification successful",
            "payment_status": "Paid",
            "order_status": "Confirmed"
        }

    except SignatureVerificationError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Invalid payment signature"
        )

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()
        print("Payment verification error:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Payment verification failed"
        )


@app.get("/payments/{payment_id}")
def get_payment_details(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    payment = db.query(Payment).join(Order).filter(
        Payment.payment_id == payment_id,
        Order.user_id == current_user.user_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    return {
        "payment_id": payment.payment_id,
        "order_id": payment.order_id,
        "gateway": payment.gateway,
        "gateway_order_id": payment.gateway_order_id,
        "gateway_payment_id": payment.gateway_payment_id,
        "amount": payment.amount,
        "currency": payment.currency,
        "status": payment.status,
        "created_at": payment.created_at
    }


@app.get("/payments", status_code=status.HTTP_200_OK)
def get_my_payments(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    payments = db.query(Payment).join(Order).filter(
        Order.user_id == current_user.user_id
    ).order_by(Payment.created_at.desc()).all()

    return [
        {
            "payment_id": payment.payment_id,
            "order_id": payment.order_id,
            "gateway": payment.gateway,
            "gateway_order_id": payment.gateway_order_id,
            "gateway_payment_id": payment.gateway_payment_id,
            "amount": payment.amount,
            "currency": payment.currency,
            "status": payment.status,
            "created_at": payment.created_at
        }
        for payment in payments
    ]


@app.get("/admin/payments", status_code=status.HTTP_200_OK)
def get_all_payments(
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    payments = db.query(Payment).order_by(
        Payment.created_at.desc()
    ).all()

    return [
        {
            "payment_id": payment.payment_id,
            "order_id": payment.order_id,
            "gateway": payment.gateway,
            "gateway_order_id": payment.gateway_order_id,
            "gateway_payment_id": payment.gateway_payment_id,
            "amount": payment.amount,
            "currency": payment.currency,
            "status": payment.status,
            "created_at": payment.created_at
        }
        for payment in payments
    ]


# REFUND
@app.post("/admin/payments/{payment_id}/refund")
def refund_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin)
):
    try:
        payment = db.query(Payment).filter(
            Payment.payment_id == payment_id
        ).first()

        if not payment:
            raise HTTPException(
                status_code=404,
                detail="Payment not found"
            )

        if payment.status != "Paid":
            raise HTTPException(
                status_code=400,
                detail="Only paid payments can be refunded"
            )

        if not payment.gateway_payment_id:
            raise HTTPException(
                status_code=400,
                detail="Razorpay payment ID not found"
            )

        amount_in_paise = int(payment.amount * 100)

        refund = client.payment.refund(
            payment.gateway_payment_id,
            {"amount": amount_in_paise}
        )

        if refund["status"] == "processed":
            payment.status = "Refunded"
        else:
            payment.status = "Refund Pending"

        db.commit()
        db.refresh(payment)

        return {
            "message": "Refund request submitted",
            "payment_id": payment.payment_id,
            "refund_id": refund["id"],
            "refund_status": refund["status"],
            "payment_status": payment.status
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Refund processing failed"
        )


# RAZORPAY WEBHOOK

@app.post("/payments/webhook")
async def razorpay_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    body = await request.body()

    signature = request.headers.get("X-Razorpay-Signature")
    webhook_secret = os.getenv("RAZORPAY_WEBHOOK_SECRET")

    if not signature or not webhook_secret:
        raise HTTPException(
            status_code=400,
            detail="Missing webhook signature or secret"
        )

    expected_signature = hmac.new(
        webhook_secret.encode(),
        body,
        hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(expected_signature, signature):
        raise HTTPException(
            status_code=400,
            detail="Invalid webhook signature"
        )

    try:
        event_data = json.loads(body)
        event = event_data.get("event")

        if event not in [
            "payment.captured",
            "payment.failed",
            "refund.processed",
            "refund.failed"
        ]:
            return {"message": "Event ignored"}

        if event in ["payment.captured", "payment.failed"]:

            payment_entity = event_data["payload"]["payment"]["entity"]

            payment = db.query(Payment).filter(
                Payment.gateway_order_id == payment_entity["order_id"]
            ).with_for_update().first()

            if not payment:
                raise HTTPException(
                    status_code=404,
                    detail="Payment record not found"
                )

            if event == "payment.captured":
                if payment.status != "Paid":
                    payment.status = "Paid"
                    payment.gateway_payment_id = payment_entity["id"]
                    payment.order.status = "Confirmed"

            elif event == "payment.failed":
                if payment.status not in ["Paid", "Refunded"]:
                    payment.status = "Failed"
                    payment.gateway_payment_id = payment_entity["id"]

        elif event in ["refund.processed", "refund.failed"]:

            refund_entity = event_data["payload"]["refund"]["entity"]

            payment = db.query(Payment).filter(
                Payment.gateway_payment_id == refund_entity["payment_id"]
            ).with_for_update().first()

            if not payment:
                raise HTTPException(
                    status_code=404,
                    detail="Payment record not found for refund"
                )

            if event == "refund.processed":
                payment.status = "Refunded"

            elif event == "refund.failed":
                payment.status = "Refund Failed"

        db.commit()

        return {
            "message": "Webhook processed successfully",
            "event": event
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Webhook processing failed"
        )


# FORGOT PASSWORD
@app.post("/forgot-password")
def forgot_password(
    request: ForgotPasswordRequest
):
    supabase = get_supabase_client()

    frontend_url = os.getenv("FRONTEND_RESET_URL")

    if not frontend_url:
        raise HTTPException(
            status_code=500,
            detail="Frontend reset URL is not configured"
        )

    try:
        supabase.auth.reset_password_for_email(
            request.email,
            options={
                "redirect_to": frontend_url
            }
        )

        return {
            "message": (
                "If the email is registered, "
                "a reset link will be sent."
            )
        }

    except Exception as e:
        print("FORGOT PASSWORD ERROR:", str(e))

        # Avoid exposing whether an email is registered.
        return {
            "message": (
                "If the email is registered, "
                "a reset link will be sent."
            )
        }

# RESET PASSWORD
@app.post("/reset-password")
def reset_password(request: ResetPasswordRequest):
    supabase = get_supabase_client()

    try:
        response = supabase.auth.verify_otp({
            "token_hash": request.token,
            "type": "recovery"
        })

        if not response or not response.user or not response.session:
            raise HTTPException(
                status_code=400,
                detail="Invalid or expired reset token"
            )

        update_response = supabase.auth.update_user({
            "password": request.new_password
        })

        if not update_response or not update_response.user:
            raise HTTPException(
                status_code=400,
                detail="Unable to update password"
            )

        return {
            "message": "Password reset successfully"
        }

    except HTTPException:
        raise


    except Exception as e:

        print("RESET PASSWORD ERROR TYPE:", type(e).__name__)

        print("RESET PASSWORD ERROR:", repr(e))

        print("ERROR MESSAGE:", getattr(e, "message", None))

        print("ERROR CODE:", getattr(e, "code", None))

        print("ERROR STATUS:", getattr(e, "status", None))

        raise HTTPException(

            status_code=400,

            detail="Password reset verification failed"

        )