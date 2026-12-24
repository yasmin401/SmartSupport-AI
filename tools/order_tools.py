
import logging
from typing import Annotated

from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.exc import SQLAlchemyError

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from database.connection import SessionLocal
from database.models import Order, OrderItem


logger = logging.getLogger(__name__)


@tool
def lookup_order(
    order_number: str,
    customer_id: Annotated[int, InjectedState("customer_id")]
) -> str:
    """
    Look up the status and details of an order belonging
    to the currently authenticated customer.

    Use this tool when customers ask about order tracking,
    order status, or order items.

    Args:
        order_number: The customer's order number.

    Customer identity is injected by the application.
    Never ask the customer for a customer_id.
    """

    order_number = order_number.strip().upper()

    if not order_number:
        return "Please provide your order number."

    if not isinstance(customer_id, int) or customer_id <= 0:
        return "Customer identity is unavailable. Please contact support."

    try:

        with SessionLocal() as session:

            statement = (
                select(Order)
                .options(
                    selectinload(Order.items).selectinload(
                        OrderItem.product
                    ),
                    selectinload(Order.refund_requests)
                )
                .where(
                    Order.order_number == order_number,
                    Order.customer_id == customer_id
                )
            )

            order = session.scalar(statement)

            if order is None:
                return (
                    "I couldn't find an order with this number "
                    "under your account. Please check the order "
                    "number and try again."
                )

            # Format order information
            result = [
                f"Order Number: {order.order_number}",
                f"Status: {order.status.replace('_', ' ').title()}",
                f"Total: {order.total:,.2f} EGP",
                f"Order Date: {order.created_at.strftime('%Y-%m-%d')}",
                "",
                "Order Items:"
            ]

            for item in order.items:

                product_name = (
                    item.product.name
                    if item.product
                    else "Unknown Product"
                )

                result.append(
                    f"- {product_name} | "
                    f"Quantity: {item.quantity} | "
                    f"Unit Price: {item.unit_price:,.2f} EGP"
                )

            # Include refund information if available
            if order.refund_requests:

                result.append("")
                result.append("Refund Requests:")

                for refund in order.refund_requests:

                    result.append(
                        f"- Request #{refund.id}: "
                        f"{refund.status.title()} | "
                        f"Amount: {refund.requested_amount:,.2f} EGP"
                    )

            return "\n".join(result)

    except SQLAlchemyError:

        logger.exception("Order lookup failed")

        return (
            "The order tracking service is temporarily unavailable. "
            "Please try again later."
        )
