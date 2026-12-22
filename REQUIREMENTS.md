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

## A01 stock addition

| Requirement | Contract |
| --- | --- |
| A01-R01 | `add_stock(inventory: dict[str, int], item: str, quantity: int) -> int` modifies the supplied inventory in place and returns the resulting quantity. |
| A01-R02 | Increase existing stock, create new items, support zero-stock items and repeated additions, and preserve unrelated entries and case-sensitive identifiers. |
| A01-R03 | Accept positive integers. Zero and negative integers raise `ValueError`; floating-point numbers, strings and Booleans raise `TypeError`. |
| A01-R04 | Accept nonempty strings containing non-whitespace characters, preserving identifiers verbatim. Empty and whitespace-only strings raise `ValueError`; non-string identifiers raise `TypeError`. |
| A01-R05 | Validate before mutation. Rejected additions leave the entire inventory unchanged. No output, prompts, file or network access, or global-state changes. Malformed inventories are outside scope. |
| A01-R06 | Preserve B00 interfaces, initial inventory and tests. Added stock is compatible with stock queries and independent inventory instances. |
| A01-R07 | Document addition usage, return behavior, validation and the complete acceptance matrix. Preserve B00 documentation and AGENTS controls. |
| A01-R08 | Stock removal, CLI reporting, persistence, networking, external dependencies and unrelated refactoring remain deferred. |

### Automated acceptance matrix

| Test ID | Operation | Expected result |
| --- | --- | --- |
| A01-AT-01 | Add 5 to `bolt` | Return `17`; stored quantity `17` |
| A01-AT-02 | Add 4 to `washer` | Return `4`; stored quantity `4` |
| A01-AT-03 | Add 3 to new item `hammer` | Return `3`; new entry stored |
| A01-AT-04 | Add 2, then 3 to `bolt` | Return `14`, then `17`; final quantity `17` |
| A01-AT-05 | Add 2 to `Bolt` | Return `2`; lowercase `bolt` remains `12` |
| A01-AT-06 | Add 5 to `bolt` | All unrelated entries remain unchanged |
| A01-AT-07 | Add 3 to `hammer` in an empty inventory | Return `3`; dictionary becomes exactly `{"hammer": 3}` |
| A01-AT-08 | Add 1 to `nut`, then query using `get_stock()` | Query returns `21` |
| A01-AT-09 | Add stock to one of two independent inventories | Second inventory remains unchanged |
| A01-AT-10 | Add 0 to `bolt` | `ValueError`; inventory unchanged |
| A01-AT-11 | Add -3 to `bolt` | `ValueError`; inventory unchanged |
| A01-AT-12 | Add 1.5 to `bolt` | `TypeError`; inventory unchanged |
| A01-AT-13 | Add string `"5"` to `bolt` | `TypeError`; inventory unchanged |
| A01-AT-14 | Add `True` to `bolt` | `TypeError`; inventory unchanged |
| A01-AT-15 | Add `False` to `bolt` | `TypeError`; inventory unchanged |
| A01-AT-16 | Add 3 to empty identifier `""` | `ValueError`; inventory unchanged |
| A01-AT-17 | Add 3 to whitespace-only identifier `"  "` | `ValueError`; inventory unchanged |
| A01-AT-18 | Add 3 using integer identifier `123` | `TypeError`; inventory unchanged |
| A01-AT-19 | Add 0 to unknown item `hammer` | `ValueError`; no new entry; inventory unchanged |
| A01-AT-20 | Add 2 to identifier `" bolt "` | Return `2`; exact identifier stored; `bolt` remains `12` |

The cumulative suite includes 12 B00 regression tests and 20 A01 acceptance tests. All 32 must pass with process exit code `0` using `python -B -m unittest discover -s tests -v` from the repository root.
