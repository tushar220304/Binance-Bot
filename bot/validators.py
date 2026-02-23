class ValidationError(Exception):
    pass

def validate_symbol(symbol):
    if not symbol:
        raise ValidationError("Symbol is required")
    symbol = symbol.upper()
    if len(symbol) < 5:
        raise ValidationError("Symbol too short")
    if not symbol.endswith("USDT"):
        raise ValidationError("Symbol must end with USDT")
    return symbol

def validate_side(side):
    if not side:
        raise ValidationError("Side is required")
    side = side.upper()
    if side not in ["BUY", "SELL"]:
        raise ValidationError("Side must be BUY or SELL")
    return side

def validate_order_type(order_type):
    if not order_type:
        raise ValidationError("Order type is required")
    order_type = order_type.upper()
    if order_type not in ["MARKET", "LIMIT"]:
        raise ValidationError("Order type must be MARKET or LIMIT")
    return order_type

def validate_quantity(quantity):
    try:
        qty = float(quantity)
    except (ValueError, TypeError):
        raise ValidationError("Quantity must be a number")
    if qty <= 0:
        raise ValidationError("Quantity must be positive")
    return qty

def validate_price(price, order_type):
    if order_type == "MARKET":
        return None
    if price is None:
        raise ValidationError("Price is required for LIMIT orders")
    try:
        p = float(price)
    except (ValueError, TypeError):
        raise ValidationError("Price must be a number")
    if p <= 0:
        raise ValidationError("Price must be positive")
    return p
