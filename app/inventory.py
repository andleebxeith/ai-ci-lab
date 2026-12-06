def add_stock(stock, item, qty):
    """Add qty units of item to the stock dict and return the dict."""
    if qty <= 0:
        raise ValueError("qty must be positive")
    stock[item] = stock.get(item, 0) + qty
    return stock


def remove_stock(stock, item, qty):
    """Remove qty units of item. Raise ValueError if more is requested
    than is held."""
    if qty <= 0:
        raise ValueError("qty must be positive")
    held = stock.get(item, 0)
    if qty > held:
        raise ValueError(f"Cannot remove {qty} {item}: only {held} in stock")
    stock[item] = held - qty
    return stock


def low_stock(stock, threshold):
    """Return a sorted list of items whose quantity is at or below threshold."""
    return sorted(item for item, qty in stock.items() if qty <= threshold)
