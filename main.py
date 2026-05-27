"""
Finances - Desktop Smart Finance Tracker
Entry point of the application.
"""

import sys
import logging
from app.models.db_manager import DatabaseManager
from app.controllers.finance_controller import FinanceController
from app.views.main_window import MainWindow

# Configure logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

def main():
    """Initializes the database, business controllers, views, and launches the Tkinter app loop."""
    try:
        logger.info("Initializing SQLite databases...")
        # 1. Setup SQLite databases and schema models
        DatabaseManager.initialize_database()
        
        logger.info("Starting Finance Controller...")
        # 2. Boot business logic controller
        controller = FinanceController()
        
        logger.info("Launching CustomTkinter Main Window GUI...")
        # 3. Spin up main CustomTkinter GUI view frame
        app = MainWindow(controller=controller)
        
        # 4. Block on UI event listening loops
        app.mainloop()
        
        logger.info("Finances tracker application closed cleanly.")
        
    except Exception as e:
        logger.critical("Fatal error starting tracker application: %s", e, exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
