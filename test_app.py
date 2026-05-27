"""
Automated unit tests for Database Models, DAL, and Controller Alert Logic.
Run with: python test_app.py
"""

import os
import unittest
from datetime import datetime

# 1. Override the production DB path to a temporary test database before importing components
import app.config
TEST_DB_NAME = "test_finance_tracker.db"
app.config.DB_PATH = os.path.join(app.config.BASE_DIR, TEST_DB_NAME)

from app.models.db_manager import DatabaseManager
from app.models.transaction_model import TransactionModel
from app.models.budget_model import BudgetModel
from app.controllers.finance_controller import FinanceController

class TestSmartFinanceTracker(unittest.TestCase):
    """Test suite covering database setups, CRUD operations, KPI math, and budget alarms."""
    
    @classmethod
    def setUpClass(cls):
        """Pre-test environment setup: initialize schema in the test database."""
        DatabaseManager.initialize_database()
        cls.controller = FinanceController()

    @classmethod
    def tearDownClass(cls):
        """Post-test cleanup: delete the temporary test database file."""
        if os.path.exists(app.config.DB_PATH):
            try:
                os.remove(app.config.DB_PATH)
            except OSError:
                pass

    def setUp(self):
        """Clears test tables before running each individual test case to keep them isolated."""
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM transactions")
            cursor.execute("DELETE FROM preferences")
            # Reinsert default budget
            cursor.execute("INSERT INTO preferences (key, value) VALUES ('monthly_budget', '1000.00')")
            conn.commit()

    def test_database_init(self):
        """Verifies database tables and preference values exist."""
        with DatabaseManager.get_connection() as conn:
            cursor = conn.cursor()
            
            # Check tables exist
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='transactions'")
            self.assertIsNotNone(cursor.fetchone())
            
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='preferences'")
            self.assertIsNotNone(cursor.fetchone())
            
            # Check default budget
            budget = BudgetModel.get_monthly_budget()
            self.assertEqual(budget, 1000.00)

    def test_transaction_crud(self):
        """Verifies transaction database inputs, reads, and deletions work successfully."""
        today = datetime.today().strftime("%Y-%m-%d")
        
        # 1. Add Income
        inc_id = TransactionModel.add_transaction(
            amount=5000.00,
            type_="income",
            category="Salary",
            date_str=today,
            notes="Monthly salary check"
        )
        self.assertIsNotNone(inc_id)
        
        # 2. Add Expense
        exp_id = TransactionModel.add_transaction(
            amount=120.50,
            type_="expense",
            category="Food",
            date_str=today,
            notes="Weekly grocery"
        )
        self.assertIsNotNone(exp_id)
        
        # 3. Retrieve All and Verify
        txs = TransactionModel.get_all_transactions()
        self.assertEqual(len(txs), 2)
        
        # Ensure correct mapping
        self.assertEqual(txs[0]["id"], exp_id)  # Most recent first in DESC order
        self.assertEqual(txs[1]["id"], inc_id)
        self.assertEqual(txs[0]["amount"], 120.50)
        self.assertEqual(txs[1]["category"], "Salary")
        
        # 4. Delete Single Transaction
        success = TransactionModel.delete_transaction(exp_id)
        self.assertTrue(success)
        
        txs_after_del = TransactionModel.get_all_transactions()
        self.assertEqual(len(txs_after_del), 1)
        self.assertEqual(txs_after_del[0]["id"], inc_id)

    def test_monthly_aggregations(self):
        """Ensures monthly summaries and category distributions sum correctly."""
        today_month = datetime.today().strftime("%Y-%m")
        today = datetime.today().strftime("%Y-%m-%d")
        
        # Add Income and Expenses
        TransactionModel.add_transaction(3000.00, "income", "Salary", today)
        TransactionModel.add_transaction(150.00, "expense", "Food", today)
        TransactionModel.add_transaction(80.00, "expense", "Food", today)
        TransactionModel.add_transaction(250.00, "expense", "Rent", today)
        
        # 1. Test Summary
        summary = TransactionModel.get_monthly_summary(today_month)
        self.assertEqual(summary["income"], 3000.00)
        self.assertEqual(summary["expense"], 480.00)
        self.assertEqual(summary["balance"], 2520.00)
        
        # 2. Test Category Breakdown
        cat_breakdown = TransactionModel.get_monthly_category_expenses(today_month)
        self.assertEqual(cat_breakdown["Food"], 230.00)  # 150 + 80
        self.assertEqual(cat_breakdown["Rent"], 250.00)

    def test_controller_alert_logic(self):
        """Checks that 80% budget ceilings trigger alarms correctly on the view model."""
        today = datetime.today().strftime("%Y-%m-%d")
        
        # Initialize budget at $1,000.00
        BudgetModel.set_monthly_budget(1000.00)
        
        # Scenario A: Spend $500 (50% of budget) -> Alert should be inactive
        TransactionModel.add_transaction(500.00, "expense", "Utilities", today)
        data = self.controller.get_dashboard_data()
        self.assertEqual(data["total_expense"], 500.00)
        self.assertFalse(data["alert_active"])
        self.assertEqual(data["alert_percentage"], 50.0)
        
        # Scenario B: Spend another $300 (total $800, i.e. exactly 80% of budget) -> Alert should activate!
        # Note: add_transaction will return (success, message, alert_triggered)
        success, msg, alert_triggered = self.controller.add_transaction(300.00, "expense", "Entertainment", today)
        self.assertTrue(success)
        self.assertTrue(alert_triggered)
        
        data_after = self.controller.get_dashboard_data()
        self.assertEqual(data_after["total_expense"], 800.00)
        self.assertTrue(data_after["alert_active"])
        self.assertEqual(data_after["alert_percentage"], 80.0)
        self.assertIn("Budget Alert:", data_after["alert_message"])

if __name__ == "__main__":
    unittest.main()
