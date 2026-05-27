"""
Transaction model handling Data Access Layer (DAL) operations for transactions.
"""

from app.models.db_manager import DatabaseManager

class TransactionModel:
    """Performs CRUD and analytical operations on transactions in SQLite."""

    @staticmethod
    def add_transaction(amount: float, type_: str, category: str, date_str: str, notes: str = "") -> int:
        """
        Adds a new transaction.
        :param amount: Float value representing cash flow (absolute value is stored, type dictates positive/negative in summary)
        :param type_: 'income' or 'expense'
        :param category: The category label (e.g. 'Food', 'Salary')
        :param date_str: Date formatted as YYYY-MM-DD
        :param notes: Optional notes
        :return: Inserted row ID
        """
        query = """
            INSERT INTO transactions (amount, type, category, date, notes)
            VALUES (?, ?, ?, ?, ?)
        """
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (abs(amount), type_, category, date_str, notes))
            conn.commit()
            return cursor.lastrowid

    @staticmethod
    def delete_transaction(transaction_id: int) -> bool:
        """Deletes a single transaction by ID."""
        query = "DELETE FROM transactions WHERE id = ?"
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (transaction_id,))
            conn.commit()
            return cursor.rowcount > 0

    @staticmethod
    def delete_transactions(transaction_ids: list[int]) -> int:
        """
        Deletes multiple transactions by their IDs.
        :return: Count of successfully deleted rows.
        """
        if not transaction_ids:
            return 0
        
        # Build query dynamically for variable parameters
        placeholders = ",".join("?" for _ in transaction_ids)
        query = f"DELETE FROM transactions WHERE id IN ({placeholders})"
        
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, transaction_ids)
            conn.commit()
            return cursor.rowcount

    @staticmethod
    def get_all_transactions() -> list[dict]:
        """Returns all transactions sorted chronologically by date descending."""
        query = "SELECT * FROM transactions ORDER BY date DESC, id DESC"
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    @staticmethod
    def get_monthly_summary(year_month: str) -> dict:
        """
        Calculates total income, expense, and net balance for a specific month.
        :param year_month: Format 'YYYY-MM'
        :return: Dictionary containing 'income', 'expense', and 'balance'
        """
        query = """
            SELECT type, SUM(amount) as total
            FROM transactions
            WHERE strftime('%Y-%m', date) = ?
            GROUP BY type
        """
        summary = {"income": 0.0, "expense": 0.0, "balance": 0.0}
        
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (year_month,))
            rows = cursor.fetchall()
            
            for row in rows:
                t_type = row["type"]
                total = row["total"] if row["total"] is not None else 0.0
                if t_type == "income":
                    summary["income"] = total
                elif t_type == "expense":
                    summary["expense"] = total
            
            summary["balance"] = summary["income"] - summary["expense"]
            return summary

    @staticmethod
    def get_monthly_category_expenses(year_month: str) -> dict:
        """
        Aggregates all expenses by their category for a specific month.
        :param year_month: Format 'YYYY-MM'
        :return: Dictionary of category -> total_amount (positive numbers)
        """
        query = """
            SELECT category, SUM(amount) as total
            FROM transactions
            WHERE strftime('%Y-%m', date) = ? AND type = 'expense'
            GROUP BY category
            ORDER BY total DESC
        """
        category_breakdown = {}
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (year_month,))
            rows = cursor.fetchall()
            
            for row in rows:
                category_breakdown[row["category"]] = row["total"] or 0.0
                
        return category_breakdown
