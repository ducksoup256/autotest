def format_inventory(inventory: dict[str, int]) -> str:
    """Return a sorted inventory report without changing the inventory."""
    lines = ["Workshop inventory"]
    lines.extend(f"{item}: {inventory[item]}" for item in sorted(inventory))
    lines.append(f"Total units: {sum(inventory.values())}")
    return "\n".join(lines)
