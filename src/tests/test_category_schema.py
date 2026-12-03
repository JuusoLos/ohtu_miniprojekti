import sqlite3
import unittest
from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[1] / "schema.sql"

class CategorySchemaTests(unittest.TestCase):
    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        self.connection.executescript(
            SCHEMA.read_text(encoding="utf-8")
        )

    def tearDown(self):
        self.connection.close()

    def test_category_can_be_saved(self):
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)",
            ("Databases",),
        )

        result = self.connection.execute(
            "SELECT name FROM category WHERE name = ?",
            ("Databases",),
        ).fetchone()

        self.assertEqual(result[0], "Databases")

    def test_category_name_is_unique(self):
        sql = "INSERT INTO category (name) VALUES (?)"

        self.connection.execute(sql, ("Databases",))

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(sql, ("Databases",))

    def test_category_name_is_required(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                "INSERT INTO category (name) VALUES (?)",
                (None,),
            )

    def test_category_id_is_generated(self):
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Databases",)
        )
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Algorithms",)
        )

        ids = self.connection.execute(
            "SELECT id FROM category ORDER BY id"
        ).fetchall()

        self.assertEqual(ids, [(1,), (2,)])

    def test_multiple_categories_can_be_saved(self):
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Databases",)
        )
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Algorithms",)
        )

        count = self.connection.execute(
            "SELECT COUNT(*) FROM category"
        ).fetchone()[0]

        self.assertEqual(count, 2)

    def test_citation_can_be_linked_to_category(self):
        self.connection.execute(
            "INSERT INTO citations "
            "(citation_key, author, title, journal, year, type) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("CBH91", "Collins", "Test article", "Journal", 1991, "article"),
        )
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Databases",)
        )
        self.connection.execute(
            "INSERT INTO citation_categories (citation_id, category_id) "
            "VALUES (?, ?)",
            (1, 1),
        )

        result = self.connection.execute(
            "SELECT c.name FROM category c "
            "JOIN citation_categories cc ON cc.category_id = c.id "
            "WHERE cc.citation_id = ?",
            (1,),
        ).fetchone()

        self.assertEqual(result[0], "Databases")

    def test_citation_can_have_multiple_categories(self):
        self.connection.execute(
            "INSERT INTO citations "
            "(citation_key, author, title, journal, year, type) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("CBH91", "Collins", "Test article", "Journal", 1991, "article"),
        )
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Databases",)
        )
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Algorithms",)
        )
        self.connection.execute(
            "INSERT INTO citation_categories (citation_id, category_id) "
            "VALUES (?, ?)",
            (1, 1),
        )
        self.connection.execute(
            "INSERT INTO citation_categories (citation_id, category_id) "
            "VALUES (?, ?)",
            (1, 2),
        )

        names = self.connection.execute(
            "SELECT c.name FROM category c "
            "JOIN citation_categories cc ON cc.category_id = c.id "
            "WHERE cc.citation_id = ? ORDER BY c.name",
            (1,),
        ).fetchall()

        self.assertEqual(names, [("Algorithms",), ("Databases",)])

    def test_category_can_have_multiple_citations(self):
        self.connection.execute(
            "INSERT INTO citations "
            "(citation_key, author, title, journal, year, type) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("CBH91", "Collins", "First", "Journal", 1991, "article"),
        )
        self.connection.execute(
            "INSERT INTO citations "
            "(citation_key, author, title, journal, year, type) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("CBH92", "Collins", "Second", "Journal", 1992, "article"),
        )
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Databases",)
        )
        self.connection.execute(
            "INSERT INTO citation_categories (citation_id, category_id) "
            "VALUES (?, ?)",
            (1, 1),
        )
        self.connection.execute(
            "INSERT INTO citation_categories (citation_id, category_id) "
            "VALUES (?, ?)",
            (2, 1),
        )

        keys = self.connection.execute(
            "SELECT c.citation_key FROM citations c "
            "JOIN citation_categories cc ON cc.citation_id = c.id "
            "WHERE cc.category_id = ? ORDER BY c.citation_key",
            (1,),
        ).fetchall()

        self.assertEqual(keys, [("CBH91",), ("CBH92",)])

    def test_citation_category_link_is_unique(self):
        self.connection.execute(
            "INSERT INTO citations "
            "(citation_key, author, title, journal, year, type) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("CBH91", "Collins", "Test article", "Journal", 1991, "article"),
        )
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Databases",)
        )
        sql = (
            "INSERT INTO citation_categories (citation_id, category_id) "
            "VALUES (?, ?)"
        )

        self.connection.execute(sql, (1, 1))

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(sql, (1, 1))

    def test_link_citation_id_is_required(self):
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Databases",)
        )

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                "INSERT INTO citation_categories (citation_id, category_id) "
                "VALUES (?, ?)",
                (None, 1),
            )

    def test_link_category_id_is_required(self):
        self.connection.execute(
            "INSERT INTO citations "
            "(citation_key, author, title, journal, year, type) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("CBH91", "Collins", "Test article", "Journal", 1991, "article"),
        )

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                "INSERT INTO citation_categories (citation_id, category_id) "
                "VALUES (?, ?)",
                (1, None),
            )

    def test_link_requires_existing_citation(self):
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Databases",)
        )

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                "INSERT INTO citation_categories (citation_id, category_id) "
                "VALUES (?, ?)",
                (9999, 1),
            )

    def test_link_requires_existing_category(self):
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.execute(
            "INSERT INTO citations "
            "(citation_key, author, title, journal, year, type) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("CBH91", "Collins", "Test article", "Journal", 1991, "article"),
        )

        with self.assertRaises(sqlite3.IntegrityError):
            self.connection.execute(
                "INSERT INTO citation_categories (citation_id, category_id) "
                "VALUES (?, ?)",
                (1, 9999),
            )

    def test_deleting_citation_removes_links(self):
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.execute(
            "INSERT INTO citations "
            "(citation_key, author, title, journal, year, type) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("CBH91", "Collins", "Test article", "Journal", 1991, "article"),
        )
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Databases",)
        )
        self.connection.execute(
            "INSERT INTO citation_categories (citation_id, category_id) "
            "VALUES (?, ?)",
            (1, 1),
        )

        self.connection.execute("DELETE FROM citations WHERE id = ?", (1,))

        count = self.connection.execute(
            "SELECT COUNT(*) FROM citation_categories"
        ).fetchone()[0]

        self.assertEqual(count, 0)

    def test_deleting_category_removes_links(self):
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.execute(
            "INSERT INTO citations "
            "(citation_key, author, title, journal, year, type) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("CBH91", "Collins", "Test article", "Journal", 1991, "article"),
        )
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Databases",)
        )
        self.connection.execute(
            "INSERT INTO citation_categories (citation_id, category_id) "
            "VALUES (?, ?)",
            (1, 1),
        )

        self.connection.execute("DELETE FROM category WHERE id = ?", (1,))

        count = self.connection.execute(
            "SELECT COUNT(*) FROM citation_categories"
        ).fetchone()[0]

        self.assertEqual(count, 0)

    def test_deleting_category_keeps_citation(self):
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.execute(
            "INSERT INTO citations "
            "(citation_key, author, title, journal, year, type) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            ("CBH91", "Collins", "Test article", "Journal", 1991, "article"),
        )
        self.connection.execute(
            "INSERT INTO category (name) VALUES (?)", ("Databases",)
        )
        self.connection.execute(
            "INSERT INTO citation_categories (citation_id, category_id) "
            "VALUES (?, ?)",
            (1, 1),
        )

        self.connection.execute("DELETE FROM category WHERE id = ?", (1,))

        count = self.connection.execute(
            "SELECT COUNT(*) FROM citations"
        ).fetchone()[0]

        self.assertEqual(count, 1)