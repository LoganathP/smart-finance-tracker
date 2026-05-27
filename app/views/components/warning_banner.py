"""
Custom Alert/Warning Banner component subclassing CTkFrame for dashboard budget alerts.
"""

import customtkinter as ctk
from app.config import COLORS, FONTS

class WarningBanner(ctk.CTkFrame):
    """An elegant, warning-styled banner showing critical alerts with an amber/orange warning theme."""
    
    def __init__(self, master, message: str = "", **kwargs):
        super().__init__(
            master,
            corner_radius=8,
            border_width=1,
            border_color=COLORS["warning"],
            # Amber light / Amber dark backgrounds
            fg_color=("#fef3c7", "#451a03"), 
            **kwargs
        )
        
        # Configure layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # 1. Warning Icon Symbol (styled text)
        self.icon_label = ctk.CTkLabel(
            self,
            text="⚠️",
            font=("Inter", 16),
            text_color=COLORS["warning"]
        )
        self.icon_label.grid(row=0, column=0, padx=(12, 6), pady=10, sticky="w")
        
        # 2. Alert Text Label
        self.message_label = ctk.CTkLabel(
            self,
            text=message,
            font=FONTS["body_bold"],
            # Dark Amber for light theme, Light Amber for dark theme
            text_color=("#92400e", "#fef3c7"),
            anchor="w",
            wraplength=600  # Wrap long text cleanly
        )
        self.message_label.grid(row=0, column=1, padx=(6, 12), pady=10, sticky="ew")
        
    def update_message(self, new_message: str):
        """Allows updating the warning banner dynamically."""
        self.message_label.configure(text=new_message)
