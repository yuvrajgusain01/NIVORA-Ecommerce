
from ecommerce_02.backend.database.dbConfig import SessionLocal
from ecommerce_02.backend.database.databaseModel import (
    Category,
    Product,
    ProductVariant
)
from pathlib import Path

db = SessionLocal()


products_data = [
    # Male Summer
    {
        "name": "Classic White T-Shirt",
        "description": "Classic white cotton t-shirt for men",
        "image": "male/summer/classic_white_tshirt.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 499
    },

    {
        "name": "Black Casual Shirt",
        "description": "Black casual shirt for men",
        "image": "male/summer/black_casual_shirt.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 799
    },
    {
        "name": "Black Cotton T-Shirt",
        "description": "Black cotton t-shirt for men",
        "image": "male/summer/black_cotton_tshirt.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 449
    },
    {
        "name": "Blue Denim Jeans",
        "description": "Blue denim jeans for men",
        "image": "male/summer/blue_denim_jeans.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 1199
    },
    {
        "name": "Beige Chinos",
        "description": "Beige casual chinos for men",
        "image": "male/summer/beige_chinos.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 999
    },
    {
        "name": "Cargo Pants",
        "description": "Casual cargo pants for men",
        "image": "male/summer/cargo_pants.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 1099
    },
    {
        "name": "Cotton Kurta",
        "description": "Lightweight cotton kurta for men",
        "image": "male/summer/cotton_kurta.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 899
    },
    {
        "name": "Formal Blue Shirt",
        "description": "Formal blue shirt for men",
        "image": "male/summer/formal_blue_shirt.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 899
    },
    {
        "name": "Linen Shirt",
        "description": "Breathable linen shirt for men",
        "image": "male/summer/linen_shirt.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 999
    },
    {
        "name": "Men's Black Printed T-Shirt",
        "description": "Black printed t-shirt for men",
        "image": "male/summer/mens_black_printed_tshirt.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 549
    },
    {
        "name": "Men's Printed T-Shirt",
        "description": "Printed casual t-shirt for men",
        "image": "male/summer/mens_printed_tshit.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 549
    },
    {
        "name": "Men's Shorts",
        "description": "Comfortable casual shorts for men",
        "image": "male/summer/mens_shorts.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 599
    },
    {
        "name": "Printed Casual Shirt",
        "description": "Printed casual shirt for men",
        "image": "male/summer/printed_casual_shirt.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 799
    },
    {
        "name": "Round Neck T-Shirt",
        "description": "Basic round neck t-shirt for men",
        "image": "male/summer/round_neck_tshirt.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 399
    },
    {
        "name": "Sports T-Shirt",
        "description": "Lightweight sports t-shirt for men",
        "image": "male/summer/sports_tshirt.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 599
    },
    {
        "name": "White T-Shirt",
        "description": "Basic white t-shirt for men",
        "image": "male/summer/white_tshirt.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Summer",
        "price": 399
    },

    # Male Winter
    {
        "name": "Black Track Pants",
        "description": "Warm black track pants for men",
        "image": "male/winter/black_track_pants.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Winter",
        "price": 899
    },
    {
        "name": "Blue Denim Jeans Winter",
        "description": "Blue denim jeans for men",
        "image": "male/winter/blue_denim_jeans02.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Winter",
        "price": 1199
    },
    {
        "name": "Denim Jacket",
        "description": "Classic denim jacket for men",
        "image": "male/winter/denim_jacket.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Winter",
        "price": 1599
    },
    {
        "name": "Green Hoodie",
        "description": "Comfortable green hoodie for men",
        "image": "male/winter/green_hoodie.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Winter",
        "price": 1199
    },
    {
        "name": "Grey Sweatshirt",
        "description": "Warm grey sweatshirt for men",
        "image": "male/winter/grey_sweatshirt.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Winter",
        "price": 999
    },
    {
        "name": "Men's Hoodie",
        "description": "Casual winter hoodie for men",
        "image": "male/winter/mens_hoodie.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Winter",
        "price": 1299
    },
    {
        "name": "Men's Jacket",
        "description": "Stylish winter jacket for men",
        "image": "male/winter/mens_jackets.jpg",
        "category": "Men",
        "gender": "Male",
        "season": "Winter",
        "price": 1799
    },

    # Female Summer
    {
        "name": "Crop Top",
        "description": "Stylish crop top for women",
        "image": "female/summer/crop_top.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 499
    },
    {
        "name": "Long Skirt",
        "description": "Casual long skirt for women",
        "image": "female/summer/long_skirt.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 799
    },
    {
        "name": "Maxi Dress",
        "description": "Elegant maxi dress for women",
        "image": "female/summer/maxi_dress.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 1299
    },
    {
        "name": "Oversized Jeans",
        "description": "Trendy oversized jeans for women",
        "image": "female/summer/oversized_jeans.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 1199
    },
    {
        "name": "Palazzo Pants",
        "description": "Comfortable palazzo pants for women",
        "image": "female/summer/palazzo_pants.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 899
    },
    {
        "name": "Party Wear Dress",
        "description": "Stylish party wear dress for women",
        "image": "female/summer/party_wear_dress.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 1599
    },
    {
        "name": "Pleated Skirt",
        "description": "Fashionable pleated skirt for women",
        "image": "female/summer/pleated_skirt.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 799
    },
    {
        "name": "Printed Saree",
        "description": "Traditional printed saree",
        "image": "female/summer/printed_saree.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 1499
    },
    {
        "name": "Women's Crop Top",
        "description": "Casual crop top for women",
        "image": "female/summer/womens_crop_top.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 499
    },
    {
        "name": "Women's Shorts",
        "description": "Comfortable summer shorts for women",
        "image": "female/summer/womens_shorts.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 599
    },
    {
        "name": "Women's Summer Dress",
        "description": "Lightweight summer dress for women",
        "image": "female/summer/womens_summer_dress.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 1199
    },
    {
        "name": "Women's Top",
        "description": "Casual everyday top for women",
        "image": "female/summer/womens_top.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 699
    },
    {
        "name": "Women's Wide Leg Jeans",
        "description": "Trendy wide leg jeans for women",
        "image": "female/summer/womens_wide_leg_jeans.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Summer",
        "price": 1299
    },

    # Female Winter
    {
        "name": "Women's Blazer",
        "description": "Elegant winter blazer for women",
        "image": "female/winter/womens_blazer.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Winter",
        "price": 1799
    },
    {
        "name": "Women's Denim Jacket",
        "description": "Stylish denim jacket for women",
        "image": "female/winter/womens_denim_jacket.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Winter",
        "price": 1499
    },
    {
        "name": "Women's Hoodie",
        "description": "Warm casual hoodie for women",
        "image": "female/winter/womens_hoodie.jpg",
        "category": "Women",
        "gender": "Female",
        "season": "Winter",
        "price": 1199
    },

    # Accessories
    {
        "name": "Casual Backpack",
        "description": "Everyday casual backpack",
        "image": "accessories/casual_backpack.jpg",
        "category": "Accessories",
        "gender": None,
        "season": None,
        "price": 999
    },
    {
        "name": "Leather Purse",
        "description": "Stylish leather purse",
        "image": "accessories/leather_purse.jpg",
        "category": "Accessories",
        "gender": None,
        "season": None,
        "price": 1299
    },
    {
        "name": "Sunglasses",
        "description": "Fashion sunglasses",
        "image": "accessories/sunglass.jpg",
        "category": "Accessories",
        "gender": None,
        "season": None,
        "price": 699
    },
]

IMAGE_DIR = Path(__file__).resolve().parent / "static" / "products"

SIZES = ["S", "M", "L", "XL"]
DEFAULT_STOCK = 10


def seed_products():
    try:
        # 1. Verify product count
        if len(products_data) != 42:
            raise ValueError(
                f"Expected 42 products, found {len(products_data)}"
            )

        # 2. Fetch categories
        categories = {
            category.category_name: category
            for category in db.query(Category).all()
        }

        # 3. Check categories and image files before insertion
        for item in products_data:
            if item["category"] not in categories:
                raise ValueError(
                    f"Category not found: {item['category']}"
                )

            image_path = IMAGE_DIR / item["image"]

            if not image_path.is_file():
                raise FileNotFoundError(
                    f"Image not found: {image_path}"
                )

        # 4. Insert products and variants
        inserted_count = 0
        skipped_count = 0

        for index, item in enumerate(products_data, start=1):

            # Prevent duplicate products by name
            existing_product = (
                db.query(Product)
                .filter(Product.product_name == item["name"])
                .first()
            )

            if existing_product:
                skipped_count += 1
                continue

            product = Product(
                product_name=item["name"],
                description=item["description"],
                image_url=f"/static/products/{item['image']}",
                gender=item["gender"],
                season=item["season"],
                category_id=categories[item["category"]].category_id,
                is_active=True
            )

            # Accessories get FREE size
            sizes = (
                ["FREE"]
                if item["category"] == "Accessories"
                else SIZES
            )

            for size in sizes:
                variant = ProductVariant(
                    size=size,
                    sku=f"PROD-{index:03d}-{size}",
                    stock=DEFAULT_STOCK,
                    price=item["price"]
                )

                product.variants.append(variant)

            db.add(product)
            inserted_count += 1

        db.commit()

        print("Product seeding completed!")
        print(f"Inserted products: {inserted_count}")
        print(f"Skipped products: {skipped_count}")

    except Exception as e:
        db.rollback()
        print(f"Seeding failed: {e}")

    finally:
        db.close()


if __name__ == "__main__":
    seed_products()

