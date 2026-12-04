"""Phase 0: register GR08 (idempotent)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from sqlalchemy import text
from _db import engine

NAME = "Graduale Romanum (Vatican Edition, 1908)"
NOTES = ("Graduale Sacrosanctae Romanae Ecclesiae de Tempore et de Sanctis, Typis Vaticanis, 1908. "
         "CMAA scan. gregobase_sources.id=1.")
with engine(rw=True).begin() as c:
    c.execute(text("INSERT IGNORE INTO p_sources (source_code, display_name, short_code, sort_order, is_active, notes) "
                   "VALUES ('GR08', :n, 'VE', 11, 1, :o)"), dict(n=NAME, o=NOTES))
    c.execute(text("INSERT IGNORE INTO p_assignment_authority (authority_code, display_name, sort_order, is_active, notes) "
                   "VALUES ('GR08', :n, 11, 1, :o)"), dict(n=NAME, o=NOTES))
