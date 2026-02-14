from fastapi import FastAPI
from database import products_collection, likes_collection
from bson import ObjectId

app = FastAPI()

@app.get("/")
def home():
    return {"message": "StyleSense Backend with MongoDB 🚀"}

@app.post("/add-product")
def add_product(product: dict):
    result = products_collection.insert_one(product)
    return {"message": "Product added", "id": str(result.inserted_id)}

@app.get("/products")
def get_products():
    products = []
    for product in products_collection.find():
        product["_id"] = str(product["_id"])
        products.append(product)
    return products

@app.get("/products/category/{category}")
def get_products_by_category(category: str):
    products = []
    query = {"category": category}
    for product in products_collection.find(query):
        product["_id"] = str(product["_id"])
        products.append(product)
    return products

# NEW LIKE SYSTEM
@app.post("/like/{product_id}")
def like_product(product_id: str):
    product = products_collection.find_one({"_id": ObjectId(product_id)})

    if not product:
        return {"message": "Product not found"}

    likes_collection.insert_one({
        "product_id": product_id,
        "product_name": product["name"],
        "category": product["category"]
    })

    return {"message": "Product liked successfully ❤️"}

@app.get("/liked-products")
def get_liked_products():
    liked = []
    for item in likes_collection.find():
        item["_id"] = str(item["_id"])
        liked.append(item)
    return liked
@app.get("/recommendations")
def get_recommendations():
    liked_items = list(likes_collection.find())

    if not liked_items:
        return {"message": "No liked products yet"}

    # Get most recent liked category
    last_liked = liked_items[-1]
    liked_category = last_liked["category"]

    recommendations = []

    for product in products_collection.find({"category": liked_category}):
        product["_id"] = str(product["_id"])

        # Avoid recommending already liked product
        if product["_id"] != last_liked["product_id"]:
            recommendations.append(product)

    return recommendations
