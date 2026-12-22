# Workshop inventory requirements

## B00 baseline

| Requirement | Contract |
| --- | --- |
| B00-R01 | `create_inventory()` returns an independent dictionary containing exactly `bolt: 12`, `nut: 20`, and `washer: 0`, with case-sensitive identifiers and nonnegative integer quantities. |
| B00-R02 | `get_stock(inventory, item)` returns the stored quantity or integer zero for unknown items, preserving case sensitivity and the inventory without output, prompts, file access or network operations. Inputs outside the declared types are outside scope. |
| B00-R03 | `workshop` and `tests` are importable packages. Importing the inventory module is silent and does not initiate application execution. |
| B00-R04 | README documents Python requirements, initialization, queries and tests. REQUIREMENTS records the acceptance matrix. AGENTS records development and review controls. |
| B00-R05 | Stock additions (A01), removals (A02), command-line reporting (A03), persistence, graphical interfaces, networking and external dependencies are deferred. Future assignments preserve accepted B00 interfaces and regression tests. |

## Automated acceptance matrix

| Test ID | Operation | Expected result |
| --- | --- | --- |
| B00-AT-01 | Create inventory | Exactly the three specified items and quantities |
| B00-AT-02 | Inspect initial quantities | All quantities are nonnegative integers |
| B00-AT-03 | Create two inventories | Distinct dictionary objects |
| B00-AT-04 | Modify the first inventory | Second inventory remains unchanged |
| B00-AT-05 | Query `bolt` | `12` |
| B00-AT-06 | Query `nut` | `20` |
| B00-AT-07 | Query `washer` | `0` |
| B00-AT-08 | Query `hammer` | `0` |
| B00-AT-09 | Query `Bolt` | `0` |
| B00-AT-10 | Query existing and unknown items | Inventory remains unchanged |
| B00-AT-11 | Query an empty inventory | `0`; dictionary remains empty |
| B00-AT-12 | Import inventory module in a fresh Python subprocess | Exit code `0`; empty stdout and stderr |

Run the cumulative suite from the repository root with `python -B -m unittest discover -s tests -v`.
