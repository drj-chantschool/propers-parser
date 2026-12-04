"""The pre-conciliar calendar lives under jurisdiction EF (user ruling 2026-12-04). Idempotent."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from sqlalchemy import text
from _db import engine

with engine(rw=True).begin() as c:
    c.execute(text("INSERT IGNORE INTO p_jurisdiction (jurisdiction_code, display_name, sort_order, is_active, notes) "
                   "VALUES ('EF', 'Extraordinary Form (pre-conciliar calendar)', 40, 1, "
                   "'Pre-1970 calendar; first used by the Vatican Edition Graduale (book GR08).')"))
