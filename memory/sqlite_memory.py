import sqlite3
from datetime import datetime
from pathlib import Path
from utils.config import Config
from utils.logger import get_logger
logger = get_logger(__name__)
class SQLiteMemory:
    def __init__(self, db_path: str | None = None) -> None:
        self.db_path = db_path or Config.SQLITE_DB_PATH
        self._initialize_db()
    def _initialize_db(self) -> None:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        schema_path = Config.DATABASE_DIR / "schema.sql"
        try:
            with sqlite3.connect(self.db_path) as conn:
                with open(schema_path, "r", encoding="utf-8") as fh:
                    conn.executescript(fh.read())
            logger.info("SQLite database initialised at %s", self.db_path)
        except Exception as exc:
            logger.error("Failed to initialise database: %s", exc)
            raise
    def insert_interaction(
        self,
        customer_name: str,
        query: str,
        intent: str,
        department: str,
        response: str,
    ) -> None:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute(
                    """
                    INSERT INTO conversations
                        (customer_name, query, intent, department, response, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (customer_name, query, intent, department, response, datetime.now().isoformat()),
                )
                conn.commit()
            logger.info("Interaction logged for customer '%s'.", customer_name)
        except Exception as exc:
            logger.error("Error inserting interaction: %s", exc)
    def get_history(self, customer_name: str, limit: int = 5) -> str:
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.execute(
                    """
                    SELECT query, intent, department, response, timestamp
                    FROM conversations
                    WHERE customer_name = ?
                    ORDER BY timestamp DESC
                    LIMIT ?
                    """,
                    (customer_name, limit),
                )
                rows = cursor.fetchall()
                if not rows:
                    return "No previous interactions found."
                lines: list[str] = []
                for row in reversed(rows):  
                    lines.append(
                        f"[{row[4]}] Intent: {row[1]} | Dept: {row[2]}\n"
                        f"  User: {row[0]}\n"
                        f"  Agent: {row[3]}\n"
                    )
                return "\n".join(lines)
        except Exception as exc:
            logger.error("Error retrieving history: %s", exc)
            return "Error retrieving conversation history."
    def clear_memory(self) -> None:
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM conversations")
                conn.commit()
            logger.info("All conversation memory cleared.")
        except Exception as exc:
            logger.error("Error clearing memory: %s", exc)