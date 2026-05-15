"""Smoke tests for package metadata."""

from __future__ import annotations

import unittest

import task_app


class TestTaskAppPackage(unittest.TestCase):
    def test_version(self) -> None:
        self.assertEqual(task_app.__version__, "0.1.0")


if __name__ == "__main__":
    unittest.main()
