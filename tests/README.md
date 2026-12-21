# Tests

## Setup

1. Install the pinned test dependencies from `tests/requirements.txt`:

```bash
python3 -m pip install -r tests/requirements.txt
```

2. Uninstall any previously installed wheel of `purpleair_data_logger` so imports resolve to the local working tree:

```bash
python3 -m pip uninstall -y purpleair_data_logger
```

## Running Tests

Run the unit test suite with coverage collection and generate an HTML report:

```bash
python3 -m coverage run -m unittest discover -s tests
python3 -m coverage html -d purpleair_data_logger_coverage_reports
```
