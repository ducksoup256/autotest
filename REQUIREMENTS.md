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

## A02 stock removal

| Requirement | Contract |
| --- | --- |
| A02-R01 | `remove_stock(inventory: dict[str, int], item: str, quantity: int) -> int` modifies the supplied inventory in place and returns the remaining quantity. |
| A02-R02 | Subtract the requested amount, support repeated removals and items introduced by stock addition, preserve unrelated entries and case-sensitive identifiers. |
| A02-R03 | Removing the exact available quantity sets stock to integer zero and retains the item. |
| A02-R04 | Excessive removal or removal from an existing zero-stock item raises `ValueError`. An unknown identifier raises `KeyError`. Rejections cannot create entries or partially remove stock. |
| A02-R05 | Accept positive integers subject to availability. Nonpositive integers raise `ValueError`; floating-point numbers, strings and both Booleans raise `TypeError`. |
| A02-R06 | Accept strings containing non-whitespace characters verbatim. Empty or whitespace-only strings raise `ValueError`; non-string identifiers raise `TypeError`. |
| A02-R07 | Validate identifier type, identifier content, quantity type, positive quantity, item existence and availability in that order before mutation. Rejections preserve the entire dictionary. No output, prompts, file or network access, or global-state changes. Malformed inventories are outside scope. |
| A02-R08 | Preserve accepted B00 and A01 implementations, tests, and initial inventory. Removal is compatible with additions, queries and independent inventories. |
| A02-R09 | Document removal usage, return behavior, zero-stock retention, validation and insufficient stock. Preserve existing documentation and controls. |
| A02-R10 | CLI reporting, persistence, networking, graphical interfaces, external dependencies and unrelated refactoring remain deferred. |

### Automated acceptance matrix

| Test ID | Operation | Expected result |
| --- | --- | --- |
| A02-AT-01 | Remove 5 from `bolt` | Return `7`; stored quantity `7` |
| A02-AT-02 | Remove 12 from `bolt` | Return `0`; `bolt` remains present with quantity `0` |
| A02-AT-03 | Remove 2, then 3 from `bolt` | Return `10`, then `7`; final quantity `7` |
| A02-AT-04 | Remove 5 from `bolt` | Entire inventory equals bolt 7, nut 20, washer 0 |
| A02-AT-05 | Add 5 to `bolt`, then remove 3 | Addition returns `17`; removal returns `14`; stored quantity `14` |
| A02-AT-06 | Add new item `hammer` with quantity 4, then remove 2 | Return `2`; stored quantity `2` |
| A02-AT-07 | Remove 1 from `nut`, then query using `get_stock()` | Removal and query both return `19` |
| A02-AT-08 | Remove stock from one of two independent inventories | First inventory updated; second unchanged |
| A02-AT-09 | Add 3 to `Bolt`, then remove 2 from `Bolt` | Return `1`; `Bolt` equals `1`; `bolt` remains `12` |
| A02-AT-10 | Add 3 to `" bolt "`, then remove 2 from that exact identifier | Return `1`; exact identifier retained; `bolt` remains `12` |
| A02-AT-11 | Remove 13 from `bolt` | `ValueError`; inventory unchanged |
| A02-AT-12 | Remove 1 from `washer` | `ValueError`; inventory unchanged |
| A02-AT-13 | Remove 1 from unknown item `hammer` | `KeyError`; inventory unchanged |
| A02-AT-14 | Remove 1 from `Bolt` | `KeyError`; inventory unchanged |
| A02-AT-15 | Remove 1 from `bolt` in an empty inventory | `KeyError`; dictionary remains empty |
| A02-AT-16 | Remove all 12 bolts, then attempt to remove another | First removal returns `0`; second raises `ValueError`; depleted entry remains present and unchanged |
| A02-AT-17 | Remove 0 from `bolt` | `ValueError`; inventory unchanged |
| A02-AT-18 | Remove -3 from `bolt` | `ValueError`; inventory unchanged |
| A02-AT-19 | Remove 1.5 from `bolt` | `TypeError`; inventory unchanged |
| A02-AT-20 | Remove string `"5"` from `bolt` | `TypeError`; inventory unchanged |
| A02-AT-21 | Remove `True` from `bolt` | `TypeError`; inventory unchanged |
| A02-AT-22 | Remove `False` from `bolt` | `TypeError`; inventory unchanged |
| A02-AT-23 | Remove 3 using identifier `""` | `ValueError`; inventory unchanged |
| A02-AT-24 | Remove 3 using identifier `"  "` | `ValueError`; inventory unchanged |
| A02-AT-25 | Remove 3 using integer identifier `123` | `TypeError`; inventory unchanged |
| A02-AT-26 | Remove 0 from unknown item `hammer` | `ValueError`, not `KeyError`; inventory unchanged |
| A02-AT-27 | Remove `True` from unknown item `hammer` | `TypeError`, not `KeyError`; inventory unchanged |
| A02-AT-28 | Remove `True` using empty identifier `""` | `ValueError`, not `TypeError`; inventory unchanged |

The cumulative suite includes 12 B00, 20 A01 and 28 A02 tests. All 60 must pass with process exit code `0` using `python -B -m unittest discover -s tests -v` from the repository root.

## A03 inventory reporting

| Requirement | Contract |
| --- | --- |
| A03-R01 | `format_inventory(inventory: dict[str, int]) -> str` returns a deterministic report without mutation, output, prompts, file or network access, or global-state changes. Malformed inventories are outside scope. |
| A03-R02 | Header `Workshop inventory`, one `identifier: quantity` line per item, and `Total units: N` using the sum of quantities. Single newlines separate lines, with no trailing newline or additional blank lines. |
| A03-R03 | Sort identifiers using `sorted(inventory)`; preserve identifiers verbatim and include zero-stock entries. |
| A03-R04 | Empty inventory reports only `Workshop inventory` and `Total units: 0`. |
| A03-R05 | `main(argv: list[str] \| None = None) -> int` reports a fresh inventory for no arguments, displays help for exactly `--help` or `-h`, and rejects all other combinations. If `argv` is `None`, use actual command-line arguments; explicit lists remain unchanged. |
| A03-R06 | Report and help go to stdout with exactly one trailing newline and no stderr. Help is `Usage: python -m workshop.cli [--help]`. Invalid arguments generate only `Error: unsupported arguments` followed by a newline on stderr. Success returns `0`; invalid arguments return `2`. |
| A03-R07 | Module execution propagates `main()` status as the process exit code. Imports are silent and do not initiate execution; direct calls return status without raising `SystemExit`. |
| A03-R08 | Reports accurately reflect additions, removals, new items and depleted items without modifying the inventory. Preserve accepted inventory interfaces and implementations. |
| A03-R09 | Document report usage, CLI invocation and output, help, exit codes, and fresh fictional inventory for each invocation. Preserve earlier documentation and controls. |
| A03-R10 | CLI stock modification, interactive menus, persistence, databases, networking, graphical interfaces, external dependencies, installers and unrelated refactoring are outside scope. |

### Automated acceptance matrix

| Test ID | Operation | Expected result |
| --- | --- | --- |
| A03-AT-01 | Format initial inventory | Exact five-line initial report with total `32` |
| A03-AT-02 | Format `{"washer": 0, "nut": 20, "bolt": 12}` | Same exact initial report regardless of insertion order |
| A03-AT-03 | Format empty inventory | Header and `Total units: 0` only |
| A03-AT-04 | Format `{"washer": 0}` | Header, `washer: 0`, `Total units: 0` |
| A03-AT-05 | Format `{"bolt": 12, "Bolt": 2}` | `Bolt: 2` precedes `bolt: 12`; total `14` |
| A03-AT-06 | Format `{" bolt ": 2, "bolt": 12}` | Exact whitespace preserved; spaced identifier first; total `14` |
| A03-AT-07 | Format `{"nut": 1000, "bolt": 25}` | Sorted item lines; total `1025` |
| A03-AT-08 | Format inventory and compare against snapshot | Entire dictionary unchanged |
| A03-AT-09 | Format identical inventory twice | Identical returned strings |
| A03-AT-10 | Capture stdout and stderr during formatting | Both empty; return value is a string |
| A03-AT-11 | Add 5 bolts, then format | Bolt quantity `17`; total `37`; other quantities unchanged |
| A03-AT-12 | Add 3 hammers, then format | Sorted report includes `hammer: 3`; total `35` |
| A03-AT-13 | Remove 5 bolts, then format | Bolt quantity `7`; total `27` |
| A03-AT-14 | Remove all 12 bolts, then format | Report retains `bolt: 0`; total `20` |
| A03-AT-15 | Add 5 bolts, remove 3 nuts, add 4 hammers, then format | Bolt `17`, hammer `4`, nut `17`, washer `0`; total `38` |
| A03-AT-16 | Attempt excessive removal of 13 bolts, then format | `ValueError`; complete report unchanged |
| A03-AT-17 | Call `main([])` with captured streams | Return `0`; exact initial report plus newline; empty stderr |
| A03-AT-18 | Call `main(["--help"])` | Return `0`; exact help output; empty stderr |
| A03-AT-19 | Call `main(["-h"])` | Return `0`; exact help output; empty stderr |
| A03-AT-20 | Call `main(["unknown"])` | Return `2`; empty stdout; exact error output |
| A03-AT-21 | Call `main(["--help", "unknown"])` | Return `2`; empty stdout; exact error output; argument list unchanged |
| A03-AT-22 | Execute CLI module in a fresh subprocess with no arguments | Process exit `0`; exact initial report plus newline; empty stderr |
| A03-AT-23 | Execute CLI module in a fresh subprocess with invalid argument | Process exit `2`; empty stdout; exact error output |
| A03-AT-24 | Import both new modules in a fresh subprocess | Process exit `0`; empty stdout and stderr |

The cumulative suite includes 12 B00, 20 A01, 28 A02 and 24 A03 tests. All 84 must pass with process exit code `0` using `python -B -m unittest discover -s tests -v` from the repository root.
