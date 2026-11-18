import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import jdogo

class TestJDogo(unittest.TestCase):

    def test_tabular_roundtrip(self):
        original = [
            {"id": 1, "name": "Alice", "score": 98.5, "active": True},
            {"id": 2, "name": "Bob", "score": 84.0, "active": False},
            {"id": 3, "name": "Charlie", "score": 91.25, "active": True}
        ]
        encoded = jdogo.dumps(original)
        self.assertTrue(encoded.startswith("@id,name,score,active"))
        decoded = jdogo.loads(encoded)
        self.assertEqual(len(decoded), 3)
        self.assertEqual(decoded[0]["name"], "Alice")
        self.assertEqual(decoded[0]["score"], 98.5)
        self.assertTrue(decoded[0]["active"])

    def test_columnar_dict(self):
        text = "@id,symbol,price\n1,AAPL,180.5\n2,MSFT,420.0"
        col = jdogo.to_columnar_dict(text)
        self.assertEqual(col["id"], [1, 2])
        self.assertEqual(col["symbol"], ["AAPL", "MSFT"])
        self.assertEqual(col["price"], [180.5, 420.0])

    def test_nulls_and_empty(self):
        text = "@id,value\n1,~\n2,\n3,hello"
        decoded = jdogo.loads(text)
        self.assertEqual(decoded[0]["value"], None)
        self.assertNotIn("value", decoded[1])  # empty cell = omitted key
        self.assertEqual(decoded[2]["value"], "hello")

    def test_escaping(self):
        original = [{"text": "Hello, world!", "desc": "Line1\nLine2", "quote": "a \"quoted\" word"}]
        encoded = jdogo.dumps(original)
        decoded = jdogo.loads(encoded)
        self.assertEqual(decoded[0]["text"], "Hello, world!")
        self.assertEqual(decoded[0]["desc"], "Line1\nLine2")
        self.assertEqual(decoded[0]["quote"], "a \"quoted\" word")

if __name__ == "__main__":
    unittest.main()
