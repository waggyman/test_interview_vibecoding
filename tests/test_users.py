"""Tests for user_manager and quota."""

from __future__ import annotations

import unittest

from task_app.users.quota import QuotaService
from task_app.users.user_manager import UserManager


class TestUserManager(unittest.TestCase):
    def test_register_and_quota(self) -> None:
        um = UserManager()
        um.register("alice", 3)
        self.assertTrue(um.has_user("alice"))
        self.assertEqual(um.get_quota("alice"), 3)

    def test_unknown_user_raises(self) -> None:
        um = UserManager()
        with self.assertRaises(KeyError):
            um.get_quota("nobody")

    def test_negative_quota_raises(self) -> None:
        um = UserManager()
        with self.assertRaises(ValueError):
            um.register("x", -1)


class TestQuotaService(unittest.TestCase):
    def setUp(self) -> None:
        self.um = UserManager()
        self.um.register("alice", 2)
        self.quota = QuotaService(self.um)

    def test_can_execute_until_limit(self) -> None:
        self.assertTrue(self.quota.can_execute("alice"))
        self.quota.consume("alice")
        self.assertTrue(self.quota.can_execute("alice"))
        self.quota.consume("alice")
        self.assertFalse(self.quota.can_execute("alice"))

    def test_executed_count(self) -> None:
        self.assertEqual(self.quota.executed_count("alice"), 0)
        self.quota.consume("alice", 2)
        self.assertEqual(self.quota.executed_count("alice"), 2)

    def test_consume_n_invalid(self) -> None:
        with self.assertRaises(ValueError):
            self.quota.consume("alice", 0)

    def test_unknown_user_raises(self) -> None:
        with self.assertRaises(KeyError):
            self.quota.can_execute("ghost")

    def test_reset_counts(self) -> None:
        self.quota.consume("alice")
        self.quota.reset_counts()
        self.assertEqual(self.quota.executed_count("alice"), 0)


if __name__ == "__main__":
    unittest.main()
