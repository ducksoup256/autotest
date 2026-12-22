# Prototype execution evidence

The following commands were executed from the repository root using the installed Python interpreter. This summary contains only synthetic test results.

```text
python -B -m unittest discover -s tests -p test_av2_protocol.py -v
Ran 28 tests
OK
PROTOCOL_TEST_EXIT=0
```

```text
python -B -m unittest -v tests.test_inventory tests.test_stock_addition tests.test_stock_removal
Ran 60 tests
OK
APPLICATION_TEST_EXIT=0
```

The protocol suite used a fake adapter and fake clock exclusively. All 28 protocol tests and all 60 existing application tests passed. No live transport or external action was exercised by the harness.
