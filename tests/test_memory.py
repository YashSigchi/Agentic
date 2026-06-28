import pytest
from pathlib import Path
from memory.sqlite_memory import SQLiteMemory
@pytest.fixture
def memory_db(tmp_path):
    import shutil
    from utils.config import Config
    schema_src = Config.DATABASE_DIR / "schema.sql"
    schema_dst = tmp_path / "database"
    schema_dst.mkdir()
    shutil.copy(schema_src, schema_dst / "schema.sql")
    original_db = Config.SQLITE_DB_PATH
    original_dir = Config.DATABASE_DIR
    Config.SQLITE_DB_PATH = str(tmp_path / "database" / "test_memory.db")
    Config.DATABASE_DIR = schema_dst
    db = SQLiteMemory(db_path=str(tmp_path / "database" / "test_memory.db"))
    db.clear_memory()
    yield db
    Config.SQLITE_DB_PATH = original_db
    Config.DATABASE_DIR = original_dir
class TestSQLiteMemory:
    def test_insert_and_retrieve(self, memory_db):
        memory_db.insert_interaction("Alice", "Hello", "Sales", "Sales", "Hi Alice!")
        history = memory_db.get_history("Alice")
        assert "User: Hello" in history
        assert "Agent: Hi Alice!" in history
    def test_multiple_interactions(self, memory_db):
        memory_db.insert_interaction("Bob", "Issue 1", "Technical Support", "Technical Support", "Fix 1")
        memory_db.insert_interaction("Bob", "Issue 2", "Billing", "Billing", "Fix 2")
        history = memory_db.get_history("Bob")
        assert "User: Issue 1" in history
        assert "User: Issue 2" in history
    def test_empty_history(self, memory_db):
        history = memory_db.get_history("NobodyHere")
        assert history == "No previous interactions found."
    def test_customer_isolation(self, memory_db):
        memory_db.insert_interaction("Alice", "Q1", "Sales", "Sales", "A1")
        memory_db.insert_interaction("Bob", "Q2", "Billing", "Billing", "A2")
        alice_history = memory_db.get_history("Alice")
        bob_history = memory_db.get_history("Bob")
        assert "Q1" in alice_history
        assert "Q2" not in alice_history
        assert "Q2" in bob_history
        assert "Q1" not in bob_history
    def test_clear_memory(self, memory_db):
        memory_db.insert_interaction("Alice", "Q1", "Sales", "Sales", "A1")
        memory_db.clear_memory()
        history = memory_db.get_history("Alice")
        assert history == "No previous interactions found."
    def test_department_stored(self, memory_db):
        memory_db.insert_interaction("Alice", "Q1", "Sales", "Sales", "A1")
        history = memory_db.get_history("Alice")
        assert "Dept: Sales" in history
    def test_history_limit(self, memory_db):
        for i in range(10):
            memory_db.insert_interaction("Alice", f"Q{i}", "Sales", "Sales", f"A{i}")
        history = memory_db.get_history("Alice", limit=3)
        assert history.count("User:") == 3