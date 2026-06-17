# File Integrity Monitor

[![tests](https://github.com/ayondey47/file-integrity-monitor/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/file-integrity-monitor/actions/workflows/tests.yml)

A dependency-free file integrity monitor. It records a baseline of **SHA-256**
hashes for every file under a directory, then later compares the live filesystem
against that baseline to report what was **added**, **removed**, or **modified**.

This is the core idea behind host-based intrusion detection tools like Tripwire
and AIDE: you can't always stop a file from being tampered with, but you can
reliably detect that it happened.

## Install

Python 3.10+ standard library only.

```bash
git clone https://github.com/ayondey47/file-integrity-monitor.git
cd file-integrity-monitor
```

## Usage

```bash
# 1. Record a baseline of a directory you trust
python cli.py baseline ./myproject -o baseline.json

# 2. Later, check for changes
python cli.py check ./myproject -b baseline.json
```

```
$ python cli.py check ./myproject -b baseline.json
CHANGES DETECTED: 1 added, 1 removed, 1 modified
  ~ modified: config.txt
  + added:    extra.txt
  - removed:  data.txt
```

`check` exits `0` when nothing changed and `1` when changes are found, so it can
run as a scheduled job or CI gate that alerts on drift.

## Library use

```python
from integritymonitor import build_baseline, compare

baseline = build_baseline("./myproject")
# ... time passes ...
report = compare(baseline, build_baseline("./myproject"))
report.clean        # True if nothing changed
report.modified     # list of changed paths
```

Baseline paths are normalized to forward slashes, so a baseline recorded on
Windows can be checked on Linux and vice versa.

## Tests

```bash
python -m pytest
```

8 tests cover hashing correctness (vs. `hashlib`), relative-path keys, the
clean case, and added/removed/modified detection, using pytest's `tmp_path`.

## License

MIT — see [LICENSE](LICENSE).
