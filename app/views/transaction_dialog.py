"""
Custom modal dialog for adding financial transactions, subclassing CTkToplevel.
"""

import customtkinter as ctk
from datetime import datetime
from app.config import COLORS, FONTS, CATEGORIES

class TransactionDialog(ctk.CTkToplevel):
    """Modern modal input form for adding transactions with validation."""
    
    def __init__(self, parent, on_save_callback, **kwargs):
        super().__init__(parent, **kwargs)
        self.parent = parent
        self.on_save_callback = on_save_callback
        
        # Configure Dialog Window
        self.title("Add Transaction")
        self.geometry("420x520")
        self.resizable(False, False)
        
        # Make modal-like (redirect inputs to this window)
        self.lift()
        self.grab_set()
        self.focus_set()
        self.after(10, self._center_on_parent)
        
        # Internal configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Container frame for padding
        self.container = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color="transparent"
        )
        self.container.grid(row=0, column=0, padx=24, pady=24, sticky="nsew")
        self.container.grid_columnconfigure((0, 1), weight=1)
        
        self._build_ui()
        
    def _center_on_parent(self):
        """Centers the dialog window exactly in the middle of the parent window."""
        self.update_idletasks()
        parent_x = self.parent.winfo_x()
        parent_y = self.parent.winfo_y()
        parent_w = self.parent.winfo_width()
        parent_h = self.parent.winfo_height()
        
        dialog_w = self.winfo_width()
        dialog_h = self.winfo_height()
        
        x = parent_x + (parent_w // 2) - (dialog_w // 2)
        y = parent_y + (parent_h // 2) - (dialog_h // 2)
        
        # Prevent window appearing off-screen
        x = max(0, x)
        y = max(0, y)
        
        self.geometry(f"{dialog_w}x{dialog_h}+{x}+{y}")
        
    def _build_ui(self):
        """Assembles form widgets."""
        # 1. Dialog Heading
        self.heading = ctk.CTkLabel(
            self.container,
            text="New Transaction",
            font=FONTS["header"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"]),
            anchor="w"
        )
        self.heading.grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky="ew")
        
        # 2. Type Selector (Income vs Expense Segmented Button)
        self.lbl_type = ctk.CTkLabel(self.container, text="Transaction Type", font=FONTS["body_bold"], anchor="w")
        self.lbl_type.grid(row=1, column=0, columnspan=2, pady=(0, 4), sticky="w")
        
        self.type_var = ctk.StringVar(value="Expense")
        self.type_select = ctk.CTkSegmentedButton(
            self.container,
            values=["Income", "Expense"],
            variable=self.type_var,
            font=FONTS["body_bold"],
            selected_color=COLORS["primary"],
            selected_hover_color=COLORS["primary_hover"]
        )
        self.type_select.grid(row=2, column=0, columnspan=2, pady=(0, 16), sticky="ew")
        
        # 3. Amount Input
        self.lbl_amount = ctk.CTkLabel(self.container, text="Amount ($)", font=FONTS["body_bold"], anchor="w")
        self.lbl_amount.grid(row=3, column=0, columnspan=2, pady=(0, 4), sticky="w")
        
        self.amount_entry = ctk.CTkEntry(
            self.container,
            placeholder_text="e.g. 45.50",
            font=FONTS["body"],
            height=35
        )
        self.amount_entry.grid(row=4, column=0, columnspan=2, pady=(0, 16), sticky="ew")
        
        # 4. Category Dropdown Options
        self.lbl_category = ctk.CTkLabel(self.container, text="Category", font=FONTS["body_bold"], anchor="w")
        self.lbl_category.grid(row=5, column=0, columnspan=2, pady=(0, 4), sticky="w")
        
        self.category_var = ctk.StringVar(value=CATEGORIES[0])
        self.category_menu = ctk.CTkOptionMenu(
            self.container,
            values=CATEGORIES,
            variable=self.category_var,
            font=FONTS["body"],
            height=35,
            fg_color=(COLORS["card_light"], COLORS["card_dark"]),
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"])
        )
        self.category_menu.grid(row=6, column=0, columnspan=2, pady=(0, 16), sticky="ew")
        
        # 5. Date Input
        self.lbl_date = ctk.CTkLabel(self.container, text="Date (YYYY-MM-DD)", font=FONTS["body_bold"], anchor="w")
        self.lbl_date.grid(row=7, column=0, columnspan=2, pady=(0, 4), sticky="w")
        
        today_str = datetime.today().strftime("%Y-%m-%d")
        self.date_entry = ctk.CTkEntry(
            self.container,
            placeholder_text="YYYY-MM-DD",
            font=FONTS["body"],
            height=35
        )
        self.date_entry.grid(row=8, column=0, columnspan=2, pady=(0, 16), sticky="ew")
        self.date_entry.insert(0, today_str)  # Default auto-populate today
        
        # 6. Notes Input
        self.lbl_notes = ctk.CTkLabel(self.container, text="Notes (Optional)", font=FONTS["body_bold"], anchor="w")
        self.lbl_notes.grid(row=9, column=0, columnspan=2, pady=(0, 4), sticky="w")
        
        self.notes_entry = ctk.CTkEntry(
            self.container,
            placeholder_text="e.g. Weekly grocery shopping",
            font=FONTS["body"],
            height=35
        )
        self.notes_entry.grid(row=10, column=0, columnspan=2, pady=(0, 16), sticky="ew")
        
        # 7. Error Banner (Hidden by default)
        self.error_label = ctk.CTkLabel(
            self.container,
            text="",
            font=FONTS["small_bold"],
            text_color=COLORS["expense"],
            anchor="w",
            wraplength=350
        )
        self.error_label.grid(row=11, column=0, columnspan=2, pady=(0, 12), sticky="w")
        
        # 8. Submit & Cancel Buttons
        self.btn_cancel = ctk.CTkButton(
            self.container,
            text="Cancel",
            font=FONTS["body_bold"],
            fg_color="transparent",
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"]),
            hover_color=(COLORS["border_light"], COLORS["border_dark"]),
            border_width=1,
            border_color=(COLORS["border_light"], COLORS["border_dark"]),
            height=40,
            command=self._cancel
        )
        self.btn_cancel.grid(row=12, column=0, padx=(0, 6), sticky="ew")
        
        self.btn_save = ctk.CTkButton(
            self.container,
            text="Save",
            font=FONTS["body_bold"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=40,
            command=self._save
        )
        self.btn_save.grid(row=12, column=1, padx=(6, 0), sticky="ew")

    def _cancel(self):
        """Closes the dialog modal window cleanly."""
        self.grab_release()
        self.destroy()

    def _save(self):
        """Runs client-side data validation, calls save hooks, and closes on success."""
        # 1. Parse and validate amount
        amount_str = self.amount_entry.get().strip()
        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError("Amount must be positive")
        except ValueError:
            self.error_label.configure(text="Error: Enter a valid positive amount (e.g. 50.25).")
            return
            
        # 2. Parse and validate date
        date_str = self.date_entry.get().strip()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            self.error_label.configure(text="Error: Enter a valid date in YYYY-MM-DD format.")
            return
            
        # 3. Retrieve type, category, and notes
        type_ = self.type_var.get().lower()  # 'income' or 'expense'
        category = self.category_var.get()
        notes = self.notes_entry.get().strip()
        
        # 4. Invoke parent callback hook
        success, message = self.on_save_callback(amount, type_, category, date_str, notes)
        
        if success:
            self._cancel()
        else:
            self.error_label.configure(text=f"Error: {message}")
