"""测试环境隔离：所有 pytest 用例使用临时 SQLite，不污染开发库。"""
import atexit
import os
import shutil
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "backend"))

_TEMPDIR = tempfile.mkdtemp(prefix="life_sim_tests_")
os.environ["DB_DIR"] = _TEMPDIR
os.environ["DB_NAME"] = "test_life_simulator.db"


@atexit.register
def _cleanup_test_db():
    if os.path.basename(_TEMPDIR).startswith("life_sim_tests_"):
        shutil.rmtree(_TEMPDIR, ignore_errors=True)
