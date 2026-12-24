
import re
import logging

from sqlalchemy import select, or_
from sqlalchemy.exc import SQLAlchemyError

from langchain_core.tools import tool

from database.connection import SessionLocal
from database.models import Product


logger = logging.getLogger(__name__)


# Words that should not affect product matching
STOP_WORDS = {
    "is", "the", "do", "does", "you", "have",
    "available", "availability", "price", "how",
    "much", "cost", "what", "in", "stock",
    "of", "for", "a", "an", "i", "me",
    "can", "check", "tell", "whether"
}


@tool
def search_products(query: str) -> str:
    """
    Search the store product catalog using PostgreSQL.

    Use this tool when customers ask about product names,
    SKUs, prices, or stock availability.

    Args:
        query: Product name, keyword, or SKU.
    """

    # Extract meaningful search terms
    terms = [
        word
        for word in re.findall(r"[a-z0-9]+", query.lower())
        if len(word) > 1 and word not in STOP_WORDS
    ]

    if not terms:
        return "Please provide a valid product name or SKU."

    try:

        with SessionLocal() as session:

            # Each meaningful term must match either
            # the product name or its SKU.
            conditions = [
                or_(
                    Product.name.ilike(f"%{term}%"),
                    Product.sku.ilike(f"%{term}%")
                )
                for term in terms
            ]

            statement = (
                select(Product)
                .where(*conditions)
                .order_by(Product.name)
                .limit(10)
            )

            products = session.scalars(statement).all()

            if not products:
                return (
                    f"No products found matching '{query}'. "
                    "Please check the product name or SKU."
                )

            results = []

            for product in products:

                if not product.is_active:
                    availability = "Discontinued"

                elif product.stock > 0:
                    availability = "In Stock"

                else:
                    availability = "Out of Stock"

                price = product.price

                if price == price.to_integral_value():
                    price_text = f"{price:,.0f}"
                else:
                    price_text = f"{price:,.2f}"

                results.append(
                    f"""
Product: {product.name}
SKU: {product.sku}
Price: {price_text} EGP
Availability: {availability}
Quantity: {product.stock}
"""
                )

            return "\n".join(results)

    except SQLAlchemyError:

        logger.exception("Database product search failed")

        return (
            "The product catalog is temporarily unavailable. "
            "Please try again later."
        )


# Tools available to the Agent
# available_tools = [search_products]
