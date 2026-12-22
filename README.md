# autotest

## Workshop inventory

Requires Python 3.10 or newer. No external dependencies are needed.

Initialize an inventory and query stock:

```python
from workshop.inventory import create_inventory, get_stock

inventory = create_inventory()
get_stock(inventory, "bolt")  # 12
get_stock(inventory, "hammer")  # 0
```

Each new inventory is independent. Item identifiers are case-sensitive and stock queries leave the inventory unchanged.

Run the automated tests from the repository root:

```sh
python -B -m unittest discover -s tests -v
```

## Adding stock

Use `add_stock` to increase an existing item or introduce a new item. The function updates the supplied inventory in place and returns the resulting quantity.

```python
from workshop.inventory import add_stock, create_inventory

inventory = create_inventory()
add_stock(inventory, "bolt", 5)  # 17
add_stock(inventory, "hammer", 3)  # 3
```

The item must be a string containing at least one non-whitespace character. Valid identifiers retain their exact spelling and whitespace. The quantity must be a positive integer. Invalid types, including Boolean quantities, raise `TypeError`. Empty or whitespace-only identifiers and nonpositive integer quantities raise `ValueError`. Rejected additions leave the entire inventory unchanged.

## Removing stock

Use `remove_stock` to decrease an existing item's quantity in place and return the remaining stock.

```python
from workshop.inventory import create_inventory, remove_stock

inventory = create_inventory()
remove_stock(inventory, "bolt", 5)  # 7
```

Removing all available stock leaves the item present with quantity zero. The item and quantity use the same validation rules as stock addition. An unknown item raises `KeyError`; insufficient stock raises `ValueError`. Rejected removals leave the entire inventory unchanged.

## Inventory usage notes

Inventory quantities represent individual units. Item identifiers are case-sensitive.

Removing all available units leaves the item in the inventory with a quantity of zero.
