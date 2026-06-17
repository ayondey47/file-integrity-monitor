"""Tests for the file integrity monitor."""

import hashlib

from integritymonitor import build_baseline, compare, hash_file


def _write(path, content):
    path.write_text(content, encoding="utf-8")


def test_hash_file_matches_hashlib(tmp_path):
    f = tmp_path / "a.txt"
    _write(f, "hello world")
    expected = hashlib.sha256(b"hello world").hexdigest()
    assert hash_file(str(f)) == expected


def test_build_baseline_keys_are_relative(tmp_path):
    _write(tmp_path / "a.txt", "A")
    sub = tmp_path / "sub"
    sub.mkdir()
    _write(sub / "b.txt", "B")
    baseline = build_baseline(str(tmp_path))
    assert set(baseline) == {"a.txt", "sub/b.txt"}


def test_no_changes_is_clean(tmp_path):
    _write(tmp_path / "a.txt", "A")
    baseline = build_baseline(str(tmp_path))
    report = compare(baseline, build_baseline(str(tmp_path)))
    assert report.clean
    assert "no changes" in report.summary()


def test_detects_modified_file(tmp_path):
    f = tmp_path / "a.txt"
    _write(f, "original")
    baseline = build_baseline(str(tmp_path))
    _write(f, "tampered")
    report = compare(baseline, build_baseline(str(tmp_path)))
    assert report.modified == ["a.txt"]
    assert not report.clean


def test_detects_added_file(tmp_path):
    _write(tmp_path / "a.txt", "A")
    baseline = build_baseline(str(tmp_path))
    _write(tmp_path / "b.txt", "B")
    report = compare(baseline, build_baseline(str(tmp_path)))
    assert report.added == ["b.txt"]


def test_detects_removed_file(tmp_path):
    a = tmp_path / "a.txt"
    _write(a, "A")
    _write(tmp_path / "b.txt", "B")
    baseline = build_baseline(str(tmp_path))
    a.unlink()
    report = compare(baseline, build_baseline(str(tmp_path)))
    assert report.removed == ["a.txt"]


def test_ignore_set(tmp_path):
    _write(tmp_path / "a.txt", "A")
    _write(tmp_path / "baseline.json", "{}")
    baseline = build_baseline(str(tmp_path), ignore={"baseline.json"})
    assert "baseline.json" not in baseline
    assert "a.txt" in baseline


def test_summary_lists_each_change(tmp_path):
    f = tmp_path / "a.txt"
    _write(f, "x")
    baseline = build_baseline(str(tmp_path))
    _write(f, "y")
    _write(tmp_path / "new.txt", "n")
    text = compare(baseline, build_baseline(str(tmp_path))).summary()
    assert "modified: a.txt" in text
    assert "added:    new.txt" in text
