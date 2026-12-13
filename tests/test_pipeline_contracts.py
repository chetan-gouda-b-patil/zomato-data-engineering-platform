import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path[:0] = [
    str(ROOT / "ai"),
    str(ROOT / "scripts")
]

from sql_guard import is_safe


class SqlGuard(unittest.TestCase):

    def test_allows_read_queries(self):
        for sql in [
            "select created_at, updated_at from fct_orders",
            "SELECT * FROM dim_food WHERE food_name = 'drop; delete'",
            "with x as (select 1) select * from x;",
            "select replace(city, ' ', '') from dim_customer -- drop",
            "select insert('abc', 1, 1, 'z')",
        ]:
            self.assertTrue(is_safe(sql), sql)

    def test_blocks_writes_and_stacked_statements(self):
        for sql in [
            "delete from fct_orders",
            "select 1; drop table fct_orders",
            "with x as (select 1) delete from fct_orders",
            "select 1 -- x\n; truncate table t",
            "select 'a\\'' ; drop table t --'",
            "use role accountadmin",
            "show users",
        ]:
            self.assertFalse(is_safe(sql), sql)


if __name__ == "__main__":
    unittest.main()