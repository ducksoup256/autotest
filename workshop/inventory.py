def create_inventory() -> dict[str, int]:
    """Return a fresh inventory with the initial workshop quantities."""
    return {"bolt": 12, "nut": 20, "washer": 0}


def get_stock(inventory: dict[str, int], item: str) -> int:
    """Return the quantity for an item, or zero if it is absent."""
    return inventory.get(item, 0)
