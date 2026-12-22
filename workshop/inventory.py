def create_inventory() -> dict[str, int]:
    """Return a fresh inventory with the initial workshop quantities."""
    return {"bolt": 12, "nut": 20, "washer": 0}


def get_stock(inventory: dict[str, int], item: str) -> int:
    """Return the quantity for an item, or zero if it is absent."""
    return inventory.get(item, 0)


def add_stock(
    inventory: dict[str, int],
    item: str,
    quantity: int,
) -> int:
    """Add positive stock in place and return the resulting quantity."""
    if not isinstance(item, str):
        raise TypeError("Item must be a string")
    if not item.strip():
        raise ValueError("Item must contain non-whitespace characters")
    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise TypeError("Quantity must be an integer")
    if quantity <= 0:
        raise ValueError("Quantity must be positive")

    inventory[item] = get_stock(inventory, item) + quantity
    return inventory[item]


def remove_stock(
    inventory: dict[str, int],
    item: str,
    quantity: int,
) -> int:
    """Remove stock in place and return the remaining quantity."""
    if not isinstance(item, str):
        raise TypeError("Item must be a string")
    if not item.strip():
        raise ValueError("Item must contain non-whitespace characters")
    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise TypeError("Quantity must be an integer")
    if quantity <= 0:
        raise ValueError("Quantity must be positive")
    if item not in inventory:
        raise KeyError(item)
    if quantity >= inventory[item]:
        raise ValueError("Insufficient stock")

    inventory[item] -= quantity
    return inventory[item]
