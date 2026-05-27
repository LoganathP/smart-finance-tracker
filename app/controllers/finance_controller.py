"""
Finance Controller coordinating the business logic and communication between View and Model.
"""

from datetime import datetime
import logging
from app.models.transaction_model import TransactionModel
from app.models.budget_model import BudgetModel
from app.config import APP_NAME

# Setup basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FinanceController:
    """Coordinates core business rules, aggregates financial stats, and triggers notifications."""
    
    def __init__(self):
        self.transaction_model = TransactionModel()
        self.budget_model = BudgetModel()
        
    def _get_current_month(self) -> str:
        """Returns the current month in 'YYYY-MM' format."""
        return datetime.today().strftime("%Y-%m")

    def get_dashboard_data(self) -> dict:
        """
        Retrieves all consolidated data required for the Dashboard View.
        :return: Dict of stats, chart data, and budget alerts.
        """
        current_month = self._get_current_month()
        summary = self.transaction_model.get_monthly_summary(current_month)
        budget = self.budget_model.get_monthly_budget()
        category_expenses = self.transaction_model.get_monthly_category_expenses(current_month)
        
        # Calculate budget warning status (80% of budget)
        alert_active = False
        alert_percentage = 0.0
        alert_message = ""
        
        if budget > 0:
            spent = summary["expense"]
            alert_percentage = (spent / budget) * 100
            
            if spent >= (budget * 0.8):
                alert_active = True
                alert_message = f"Budget Alert: You have spent {alert_percentage:.1f}% of your monthly budget limit (${spent:,.2f} / ${budget:,.2f})!"
                
        return {
            "total_income": summary["income"],
            "total_expense": summary["expense"],
            "total_balance": summary["balance"],
            "budget_ceiling": budget,
            "category_expenses": category_expenses,
            "alert_active": alert_active,
            "alert_percentage": alert_percentage,
            "alert_message": alert_message
        }

    def add_transaction(self, amount: float, type_: str, category: str, date_str: str, notes: str = "") -> tuple[bool, str, bool]:
        """
        Handles adding a new transaction and triggers alert system if threshold is crossed.
        :returns: Tuple of (success_status, status_message, alert_triggered)
        """
        try:
            # Validate numeric parameters
            if amount <= 0:
                return False, "Amount must be a positive number.", False
            
            # Save to Database
            self.transaction_model.add_transaction(amount, type_, category, date_str, notes)
            
            # Check alert if this is an expense
            alert_triggered = False
            if type_ == "expense":
                alert_triggered = self.check_and_notify_budget_alert()
                
            return True, "Transaction added successfully.", alert_triggered
            
        except Exception as e:
            logger.error("Error adding transaction: %s", e)
            return False, f"Failed to add transaction: {str(e)}", False

    def delete_transactions(self, transaction_ids: list[int]) -> tuple[bool, str]:
        """
        Handles bulk deletion of transactions.
        :param transaction_ids: List of integer transaction IDs to delete
        :returns: Tuple of (success_status, status_message)
        """
        try:
            if not transaction_ids:
                return False, "No transactions selected for deletion."
                
            deleted_count = self.transaction_model.delete_transactions(transaction_ids)
            return True, f"Successfully deleted {deleted_count} transaction(s)."
        except Exception as e:
            logger.error("Error deleting transactions: %s", e)
            return False, f"Failed to delete transactions: {str(e)}"

    def get_all_transactions(self) -> list[dict]:
        """Fetches all history transactions for list/table rendering."""
        return self.transaction_model.get_all_transactions()

    def get_budget(self) -> float:
        """Retrieves monthly budget ceiling."""
        return self.budget_model.get_monthly_budget()

    def update_budget(self, new_limit: float) -> tuple[bool, str]:
        """
        Updates budget ceiling.
        :returns: Tuple of (success_status, status_message)
        """
        try:
            if new_limit < 0:
                return False, "Budget ceiling cannot be negative."
                
            self.budget_model.set_monthly_budget(new_limit)
            
            # Recheck budget ceiling after change
            self.check_and_notify_budget_alert()
            
            return True, f"Monthly budget limit updated to ${new_limit:,.2f}."
        except Exception as e:
            logger.error("Error updating budget: %s", e)
            return False, f"Failed to update budget limit: {str(e)}"

    def check_and_notify_budget_alert(self) -> bool:
        """
        Evaluates current expenses against budget limit and fires a system notification if expense >= 80%.
        :return: True if the alert was triggered/active.
        """
        current_month = self._get_current_month()
        summary = self.transaction_model.get_monthly_summary(current_month)
        budget = self.budget_model.get_monthly_budget()
        
        if budget <= 0:
            return False
            
        spent = summary["expense"]
        percent = (spent / budget) * 100
        
        if spent >= (budget * 0.8):
            # Fire Native System Notification with plyer (wrapped in safe block)
            try:
                from plyer import notification
                
                title = "Finances Budget Warning!"
                message = f"You spent {percent:.1f}% of your monthly limit (${spent:,.2f} / ${budget:,.2f})!"
                
                notification.notify(
                    title=title,
                    message=message,
                    app_name=APP_NAME,
                    timeout=5
                )
                logger.info("Sent budget warning desktop notification.")
            except Exception as e:
                # Fallback to logs if notifications are blocked or OS-unsupported
                logger.warning("Could not launch system notification: %s", e)
                
            return True
            
        return False
