import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'ai'))
from sql_guard import is_safe

class ReleaseContracts(unittest.TestCase):
    def test_read_queries(self):
        for sql in ['SELECT 1', 'WITH x AS (SELECT 1) SELECT * FROM x', "SELECT 'delete' AS word"]:
            self.assertTrue(is_safe(sql), sql)

    def test_unsafe_queries(self):
        for sql in ['CALL proc()', 'COPY INTO t FROM @s', 'SELECT 1; SELECT 2', 'GRANT ROLE r TO USER u', 'SELECT 1; DROP TABLE t', 'PUT file://x @s']:
            self.assertFalse(is_safe(sql), sql)

    def test_required_files(self):
        for name in ['snowflake/create_raw_tables.sql', 'snowflake/validate_raw_precision.sql', 'zomato/models/marts/fct_order_items.sql', 'cdc/mysql/my.cnf', 'airflow/docker-compose.yaml', 'ai/example.env', 'airflow/example.env', 'cdc/example.env', 'cdc/mysql/example.env']:
            self.assertTrue((ROOT / name).is_file(), name)
