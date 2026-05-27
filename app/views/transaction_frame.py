"""
Transaction Management View featuring a custom grid list, batch deletion, and modal addition.
"""

import customtkinter as ctk
from app.config import COLORS, FONTS
from app.views.transaction_dialog import TransactionDialog

class TransactionFrame(ctk.CTkFrame):
    """Modern transaction logs panel with multi-select deletion and custom list rows."""
    
    def __init__(self, master, controller, on_data_changed_callback, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.on_data_changed = on_data_changed_callback
        
        # Track selected IDs for bulk deletion
        self.selected_ids = set()
        self.checkbox_vars = {}  # maps transaction_id -> CTkCheckBox variable
        self.select_all_var = None
        
        # Grid Configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)  # Table area expands
        
        self._build_header_actions()
        self._build_table_headers()
        self._build_scrollable_table()
        self.refresh()
        
    def _build_header_actions(self):
        """Assembles title, search/actions, delete, and add buttons."""
        self.action_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.action_bar.grid(row=0, column=0, columnspan=2, padx=0, pady=(0, 16), sticky="ew")
        
        # Left Side Title
        self.title_label = ctk.CTkLabel(
            self.action_bar,
            text="Transaction Ledger",
            font=FONTS["title"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"])
        )
        self.title_label.pack(side="left", anchor="w")
        
        # Right Side Buttons Container
        self.btn_container = ctk.CTkFrame(self.action_bar, fg_color="transparent")
        self.btn_container.pack(side="right", fill="y")
        
        # Delete Selected Button
        self.btn_delete = ctk.CTkButton(
            self.btn_container,
            text="Delete Selected",
            font=FONTS["body_bold"],
            fg_color=COLORS["expense"],
            hover_color="#e11d48",  # Darker Rose Red
            height=35,
            command=self._on_delete_selected
        )
        self.btn_delete.pack(side="left", padx=(0, 8))
        
        # Add Transaction Button
        self.btn_add = ctk.CTkButton(
            self.btn_container,
            text="+ Add Transaction",
            font=FONTS["body_bold"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=35,
            command=self._open_add_dialog
        )
        self.btn_add.pack(side="left")

    def _build_table_headers(self):
        """Creates table headers aligned to grid columns."""
        self.header_frame = ctk.CTkFrame(
            self,
            height=40,
            corner_radius=8,
            border_width=1,
            border_color=(COLORS["border_light"], COLORS["border_dark"]),
            fg_color=(COLORS["card_light"], COLORS["card_dark"])
        )
        self.header_frame.grid(row=1, column=0, padx=0, pady=(0, 8), sticky="ew")
        self.header_frame.grid_propagate(False)
        
        # Configure columns (match row layout)
        self.header_frame.grid_columnconfigure(0, minsize=40)  # Checkbox
        self.header_frame.grid_columnconfigure(1, minsize=100) # Date
        self.header_frame.grid_columnconfigure(2, minsize=120) # Category
        self.header_frame.grid_columnconfigure(3, weight=1)     # Notes (fills space)
        self.header_frame.grid_columnconfigure(4, minsize=120) # Amount
        
        # Select All Checkbox
        self.select_all_var = ctk.BooleanVar(value=False)
        self.chk_all = ctk.CTkCheckBox(
            self.header_frame,
            text="",
            variable=self.select_all_var,
            width=20,
            height=20,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self._toggle_select_all
        )
        self.chk_all.grid(row=0, column=0, padx=(12, 0), pady=10, sticky="w")
        
        # Column Labels
        headers = [
            ("Date", 1, "w"),
            ("Category", 2, "w"),
            ("Notes", 3, "w"),
            ("Amount", 4, "e")
        ]
        
        for text, col, anchor in headers:
            padx_val = (10, 16) if anchor == "e" else (10, 10)
            lbl = ctk.CTkLabel(
                self.header_frame,
                text=text.upper(),
                font=FONTS["small_bold"],
                text_color=(COLORS["text_muted_light"], COLORS["text_muted_dark"]),
                anchor=anchor
            )
            lbl.grid(row=0, column=col, padx=padx_val, pady=10, sticky="ew" if anchor == "w" else "e")

    def _build_scrollable_table(self):
        """Prepares the scrollable view where records are populated."""
        self.table_scroll = ctk.CTkScrollableFrame(
            self,
            corner_radius=12,
            border_width=1,
            border_color=(COLORS["border_light"], COLORS["border_dark"]),
            fg_color=(COLORS["bg_light"], COLORS["bg_dark"])
        )
        self.table_scroll.grid(row=2, column=0, sticky="nsew")
        self.table_scroll.grid_columnconfigure(0, weight=1)

    def refresh(self):
        """Fetches transactions from controller and builds the table list from scratch."""
        # 1. Reset selection state
        self.selected_ids.clear()
        self.checkbox_vars.clear()
        if self.select_all_var:
            self.select_all_var.set(False)
            
        # 2. Clear old children from scroll container
        for child in self.table_scroll.winfo_children():
            child.destroy()
            
        # 3. Retrieve transactions
        transactions = self.controller.get_all_transactions()
        
        if not transactions:
            # Render visual placeholder when list is empty
            self._render_placeholder()
            return
            
        # 4. Loop and build customized card row frames
        for index, item in enumerate(transactions):
            self._render_row(index, item)

    def _render_placeholder(self):
        """Displays a clean empty state helper UI."""
        self.placeholder_frame = ctk.CTkFrame(self.table_scroll, fg_color="transparent")
        self.placeholder_frame.pack(fill="both", expand=True, pady=60)
        
        self.lbl_emoji = ctk.CTkLabel(self.placeholder_frame, text="📝", font=("Inter", 36))
        self.lbl_emoji.pack(pady=10)
        
        self.lbl_msg = ctk.CTkLabel(
            self.placeholder_frame,
            text="No transactions found for this period.\nClick '+ Add Transaction' to log your first cash flow!",
            font=FONTS["body_bold"],
            text_color=(COLORS["text_muted_light"], COLORS["text_muted_dark"]),
            justify="center"
        )
        self.lbl_msg.pack(pady=10)

    def _render_row(self, index: int, item: dict):
        """Renders an individual premium transaction row frame."""
        t_id = item["id"]
        amount = item["amount"]
        t_type = item["type"]
        category = item["category"]
        date_str = item["date"]
        notes = item["notes"] or "-"
        
        # Row Container
        row_frame = ctk.CTkFrame(
            self.table_scroll,
            height=50,
            corner_radius=8,
            border_width=1,
            border_color=(COLORS["border_light"], COLORS["border_dark"]),
            fg_color=(COLORS["card_light"], COLORS["card_dark"])
        )
        row_frame.pack(fill="x", pady=(0, 6))
        row_frame.grid_propagate(False)
        
        row_frame.grid_columnconfigure(0, minsize=40)
        row_frame.grid_columnconfigure(1, minsize=100)
        row_frame.grid_columnconfigure(2, minsize=120)
        row_frame.grid_columnconfigure(3, weight=1)
        row_frame.grid_columnconfigure(4, minsize=120)
        
        # 1. Selection Checkbox
        chk_var = ctk.BooleanVar(value=False)
        self.checkbox_vars[t_id] = chk_var
        
        chk = ctk.CTkCheckBox(
            row_frame,
            text="",
            variable=chk_var,
            width=20,
            height=20,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=lambda i=t_id, v=chk_var: self._on_checkbox_toggled(i, v)
        )
        chk.grid(row=0, column=0, padx=(12, 0), pady=12, sticky="w")
        
        # 2. Date Column
        lbl_date = ctk.CTkLabel(row_frame, text=date_str, font=FONTS["body"], anchor="w")
        lbl_date.grid(row=0, column=1, padx=10, pady=12, sticky="w")
        
        # 3. Category Column
        lbl_cat = ctk.CTkLabel(row_frame, text=category, font=FONTS["body_bold"], anchor="w")
        lbl_cat.grid(row=0, column=2, padx=10, pady=12, sticky="w")
        
        # 4. Notes Column (with auto truncation)
        notes_text = notes[:45] + "..." if len(notes) > 45 else notes
        lbl_notes = ctk.CTkLabel(
            row_frame,
            text=notes_text,
            font=FONTS["body"],
            text_color=(COLORS["text_muted_light"], COLORS["text_muted_dark"]),
            anchor="w"
        )
        lbl_notes.grid(row=0, column=3, padx=10, pady=12, sticky="w")
        
        # 5. Amount Column (+/- colored labels)
        if t_type == "income":
            amt_str = f"+${amount:,.2f}"
            amt_color = COLORS["income"]
        else:
            amt_str = f"-${amount:,.2f}"
            amt_color = COLORS["expense"]
            
        lbl_amt = ctk.CTkLabel(
            row_frame,
            text=amt_str,
            font=FONTS["body_bold"],
            text_color=amt_color,
            anchor="e"
        )
        lbl_amt.grid(row=0, column=4, padx=(10, 16), pady=12, sticky="e")

        # Premium Hover highlight binding
        def on_enter(e):
            # Highlight on hover
            row_frame.configure(border_color=COLORS["primary"])
        def on_leave(e):
            # Reset on hover exit
            row_frame.configure(border_color=(COLORS["border_light"], COLORS["border_dark"]))
            
        row_frame.bind("<Enter>", on_enter)
        row_frame.bind("<Leave>", on_leave)

    def _on_checkbox_toggled(self, transaction_id: int, var: ctk.BooleanVar):
        """Adds or removes transaction ID from deletion set based on toggle state."""
        if var.get():
            self.selected_ids.add(transaction_id)
        else:
            self.selected_ids.discard(transaction_id)
            if self.select_all_var.get():
                # Deselecting a single item should uncheck 'select all' header checkbox
                self.select_all_var.set(False)

    def _toggle_select_all(self):
        """Selects/deselects all row checkboxes in the list."""
        all_state = self.select_all_var.get()
        for t_id, chk_var in self.checkbox_vars.items():
            chk_var.set(all_state)
            if all_state:
                self.selected_ids.add(t_id)
            else:
                self.selected_ids.discard(t_id)

    def _open_add_dialog(self):
        """Launches the TransactionDialog modal entry form."""
        # We pass self.controller.add_transaction as save hook callback
        TransactionDialog(
            parent=self.winfo_toplevel(),
            on_save_callback=self._handle_add_transaction
        )

    def _handle_add_transaction(self, amount: float, type_: str, category: str, date_str: str, notes: str) -> tuple[bool, str]:
        """Wrapper callback sent to modal to trigger database entry, refresh lists, and alert parent views."""
        success, message, alert_triggered = self.controller.add_transaction(amount, type_, category, date_str, notes)
        if success:
            self.refresh()
            self.on_data_changed()  # Notify MainWindow to refresh dashboard stats!
        return success, message

    def _on_delete_selected(self):
        """Gathers checked transaction IDs, calls controller deletion, and notifies parent frames."""
        if not self.selected_ids:
            return
            
        success, message = self.controller.delete_transactions(list(self.selected_ids))
        if success:
            self.refresh()
            self.on_data_changed()  # Notify MainWindow to update stats & dashboard
        else:
            # Show a simple alert if deletion fails
            pass
