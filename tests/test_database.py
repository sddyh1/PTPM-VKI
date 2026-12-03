import sqlite3
import unittest

from src.database import DatabaseRepository


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.db = DatabaseRepository(":memory:")
        self.addCleanup(self.db.close)

    def test_add_comment(self):
        self.assertTrue(self.db.add(1, "alice", "<b>Привет</b>"))
        self.assertEqual(self.db.get_by_id(1)["message"], "<b>Привет</b>")

    def test_add_duplicate_id(self):
        self.db.add(1, "alice", "Первое")
        self.assertRaises(sqlite3.IntegrityError, self.db.add, 1, "bob", "Второе")
        self.assertEqual(self.db.get_by_id(1)["name"], "alice")

    def test_add_validates_input(self):
        self.assertRaises(TypeError, self.db.add, "1", "alice", "Текст")
        self.assertRaises(TypeError, self.db.add, 1, 123, "Текст")
        self.assertRaises(TypeError, self.db.add, 1, "alice", None)
        self.assertRaises(TypeError, self.db.add, True, "alice", "Текст")

        self.assertTrue(self.db.add(1, "я" * 256, "я" * 8096))
        self.assertRaises(ValueError, self.db.add, 2, "я" * 257, "Текст")
        self.assertRaises(ValueError, self.db.add, 2, "alice", "я" * 8097)
        self.assertIsNone(self.db.get_by_id(2))

    def test_get_by_id_finds_comment(self):
        self.db.add(1, "alice", "Первое")
        self.db.add(2, "bob", "Второе")
        self.assertEqual(self.db.get_by_id(2), {"id": 2, "name": "bob", "message": "Второе"})

    def test_get_by_id_returns_none(self):
        self.assertIsNone(self.db.get_by_id(99))

    def test_get_by_name_finds_all_comments(self):
        self.db.add(1, "alice", "Первое")
        self.db.add(2, "bob", "Второе")
        self.db.add(3, "alice", "Третье")
        self.assertCountEqual(self.db.get_by_name("alice"), [
            {"id": 1, "name": "alice", "message": "Первое"},
            {"id": 3, "name": "alice", "message": "Третье"},
        ])

    def test_get_by_name_returns_empty_list(self):
        self.db.add(1, "alice", "Первое")
        self.assertEqual(self.db.get_by_name("bob"), [])

    def test_update_changes_message_and_validates_length(self):
        self.db.add(1, "alice", "Старый текст")
        self.db.update(1, "Новый текст")
        self.assertEqual(self.db.get_by_id(1), {"id": 1, "name": "alice", "message": "Новый текст"})
        self.assertRaises(ValueError, self.db.update, 1, "я" * 8097)
        self.assertEqual(self.db.get_by_id(1)["message"], "Новый текст")

    def test_update_missing_id(self):
        self.db.update(99, "Новый текст")
        self.assertIsNone(self.db.get_by_id(99))

    def test_delete_removes_comment(self):
        self.db.add(1, "alice", "Текст")
        self.db.delete(1)
        self.assertIsNone(self.db.get_by_id(1))

    def test_delete_missing_id(self):
        self.db.add(1, "alice", "Текст")
        self.db.delete(99)
        self.assertIsNotNone(self.db.get_by_id(1))
