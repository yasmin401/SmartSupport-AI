import re
from langchain_core.tools import tool


# Temporary Store Products
PRODUCTS = [
    {
        "id": 1,
        "name": "Dell Inspiron 15 Laptop",
        "price": 32000,
        "stock": 4
    },
    {
        "id": 2,
        "name": "HP Pavilion 14 Laptop",
        "price": 28500,
        "stock": 0
    },
    {
        "id": 3,
        "name": "Logitech M185 Wireless Mouse",
        "price": 550,
        "stock": 15
    },
    {
        "id": 4,
        "name": "Anker 30W USB-C Charger",
        "price": 1200,
        "stock": 8
    },
    {
        "id": 5,
        "name": "Samsung T7 Portable SSD 1TB",
        "price": 4500,
        "stock": 3
    }
]


@tool
def search_products(query: str) -> str:
    """
    Search for products in the store catalog.

    Use this tool when customers ask about product details,
    prices, stock availability, or whether a product is available.

    Args:
        query: Product name or keyword to search for.
    """

    stop_words = {
        "is", "the", "do", "you", "have", "available",
        "availability", "price", "how", "much", "cost",
        "what", "in", "stock", "of", "for"
    }

    terms = {
        word for word in re.findall(r"[a-z0-9]+", query.lower())
        if len(word) > 1 and word not in stop_words
    }

    if not terms:
        return "Please provide a product name or keyword."

    matches = []

    for product in PRODUCTS:

        product_name = product["name"].lower()

        matched_terms = [
            term for term in terms
            if term in product_name
        ]

        if matched_terms:
            matches.append((len(matched_terms), product))

    if not matches:
        return f"No products found matching '{query}'."

    matches.sort(key=lambda item: item[0], reverse=True)

    results = []

    for score, product in matches:

        availability = (
            "In Stock" if product["stock"] > 0
            else "Out of Stock"
        )

        results.append(
            f"""
Product: {product['name']}
Price: {product['price']} EGP
Availability: {availability}
Quantity: {product['stock']}
"""
        )

    return "\n".join(results)


# Tools available to the Agent
available_tools = [search_products]