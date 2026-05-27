"""
Custom reusable KPI Card widget subclassing CTkFrame for beautiful dashboard metrics.
"""

import customtkinter as ctk
from app.config import COLORS, FONTS

class KPICard(ctk.CTkFrame):
    """A premium statistic card with an accent colored indicator stripe and modern typography."""
    
    def __init__(self, master, title: str, value: float = 0.0, accent_color: str = "#6366f1", is_currency: bool = True, **kwargs):
        super().__init__(
            master, 
            corner_radius=12,
            border_width=1,
            border_color=(COLORS["border_light"], COLORS["border_dark"]),
            fg_color=(COLORS["card_light"], COLORS["card_dark"]),
            **kwargs
        )
        
        # Configure layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure((0, 1), weight=1)
        
        # 1. Accent Left Stripe Widget
        self.stripe = ctk.CTkFrame(
            self,
            width=6,
            corner_radius=4,
            fg_color=accent_color
        )
        self.stripe.grid(row=0, column=0, rowspan=2, padx=(10, 0), pady=12, sticky="ns")
        
        # 2. Title Label
        self.title_label = ctk.CTkLabel(
            self,
            text=title.upper(),
            font=FONTS["small_bold"],
            text_color=(COLORS["text_muted_light"], COLORS["text_muted_dark"]),
            anchor="w"
        )
        self.title_label.grid(row=0, column=1, padx=(12, 16), pady=(12, 2), sticky="w")
        
        # 3. Value Label
        self.is_currency = is_currency
        self.value_label = ctk.CTkLabel(
            self,
            text=self._format_value(value),
            font=FONTS["header"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"]),
            anchor="w"
        )
        self.value_label.grid(row=1, column=1, padx=(12, 16), pady=(2, 12), sticky="w")
        
    def _format_value(self, val: float) -> str:
        """Helper to format numeric metrics as Currency or Integer."""
        if self.is_currency:
            sign = "-" if val < 0 else ""
            return f"{sign}${abs(val):,.2f}"
        return f"{int(val):,}"

    def update_value(self, new_value: float):
        """Dynamically refreshes the card text with a new value."""
        self.value_label.configure(text=self._format_value(new_value))
