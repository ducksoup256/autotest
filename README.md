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
