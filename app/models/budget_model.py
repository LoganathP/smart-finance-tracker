"""
Budget model handling Data Access Layer (DAL) operations for preferences.
"""

from app.models.db_manager import DatabaseManager

class BudgetModel:
    """Manages getting and setting the budget ceiling in SQLite preferences."""

    @staticmethod
    def get_monthly_budget() -> float:
        """
        Retrieves the monthly budget ceiling. Defaults to 1000.00 if not found.
        """
        query = "SELECT value FROM preferences WHERE key = 'monthly_budget'"
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            row = cursor.fetchone()
            if row:
                try:
                    return float(row["value"])
                except ValueError:
                    return 1000.00
            return 1000.00

    @staticmethod
    def set_monthly_budget(limit_value: float) -> bool:
        """
        Saves the monthly budget ceiling to preferences.
        """
        query = """
            INSERT INTO preferences (key, value)
            VALUES ('monthly_budget', ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
        """
        # Ensure budget is stored as positive float string
        budget_str = f"{abs(limit_value):.2f}"
        
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (budget_str,))
            conn.commit()
            return cursor.rowcount > 0
