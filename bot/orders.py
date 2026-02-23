from .validators import validate_symbol, validate_side, validate_order_type, validate_quantity, validate_price, ValidationError
from .logger import setup_logger

logger = setup_logger()

def place_order(client, symbol, side, order_type, quantity, price=None):
    try:
        symbol = validate_symbol(symbol)
        side = validate_side(side)
        order_type = validate_order_type(order_type)
        quantity = validate_quantity(quantity)
        price = validate_price(price, order_type)
    except ValidationError as e:
        logger.error(f"Validation error: {str(e)}")
        return {"error": str(e)}

    try:
        response = client.place_order(symbol, side, order_type, quantity, price)
        return {
            "success": True,
            "data": response
        }
    except Exception as e:
        logger.error(f"Order error: {str(e)}")
        return {"error": str(e)}

def format_order_response(response):
    if "error" in response:
        return f"Error: {response['error']}"

    data = response.get("data", {})

    lines = [
        "",
        "Order Placed Successfully!",
        f"  Order ID:    {data.get('orderId', 'N/A')}",
        f"  Status:      {data.get('status', 'N/A')}",
        f"  Executed:    {data.get('executedQty', 'N/A')}",
        f"  Avg Price:   {data.get('avgPrice', 'N/A')}",
        ""
    ]

    return "\n".join(lines)
