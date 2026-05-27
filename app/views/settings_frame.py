"""
Settings View allowing users to adjust monthly budget ceilings and toggle Light/Dark/System visual themes.
"""

import customtkinter as ctk
from app.config import COLORS, FONTS

class SettingsFrame(ctk.CTkFrame):
    """Configuration panel to manage financial limits and app interface preferences."""
    
    def __init__(self, master, controller, on_theme_changed_callback, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        self.on_theme_changed = on_theme_changed_callback
        
        # Grid Configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)  # Expand bottom spacer
        
        self._build_header()
        self._build_budget_settings_card()
        self._build_theme_settings_card()
        self.refresh()
        
    def _build_header(self):
        """Assembles the section title header."""
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, padx=0, pady=(0, 20), sticky="ew")
        
        self.title_label = ctk.CTkLabel(
            self.header_frame,
            text="Application Settings",
            font=FONTS["title"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"])
        )
        self.title_label.pack(side="left", anchor="w")

    def _build_budget_settings_card(self):
        """Builds the frame section to configure monthly budget limits."""
        self.budget_card = ctk.CTkFrame(
            self,
            corner_radius=12,
            border_width=1,
            border_color=(COLORS["border_light"], COLORS["border_dark"]),
            fg_color=(COLORS["card_light"], COLORS["card_dark"])
        )
        self.budget_card.grid(row=1, column=0, padx=0, pady=(0, 16), sticky="ew")
        self.budget_card.grid_columnconfigure(0, weight=1)
        
        # Header title
        self.lbl_b_title = ctk.CTkLabel(
            self.budget_card,
            text="Monthly Budget Limit Settings",
            font=FONTS["subheader"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"])
        )
        self.lbl_b_title.grid(row=0, column=0, padx=20, pady=(20, 4), sticky="w")
        
        # Subtitle description
        self.lbl_b_desc = ctk.CTkLabel(
            self.budget_card,
            text="Set a monthly expense ceiling. The system will trigger notifications when your spending reaches 80% of this limit.",
            font=FONTS["body"],
            text_color=(COLORS["text_muted_light"], COLORS["text_muted_dark"]),
            justify="left",
            wraplength=600
        )
        self.lbl_b_desc.grid(row=1, column=0, padx=20, pady=(0, 16), sticky="w")
        
        # Input block frame
        self.input_frame = ctk.CTkFrame(self.budget_card, fg_color="transparent")
        self.input_frame.grid(row=2, column=0, padx=20, pady=(0, 12), sticky="w")
        
        self.lbl_prefix = ctk.CTkLabel(
            self.input_frame,
            text="$",
            font=FONTS["header"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"])
        )
        self.lbl_prefix.pack(side="left", padx=(0, 6))
        
        self.budget_entry = ctk.CTkEntry(
            self.input_frame,
            font=FONTS["body_bold"],
            width=180,
            height=35
        )
        self.budget_entry.pack(side="left", padx=(0, 12))
        
        self.btn_save = ctk.CTkButton(
            self.input_frame,
            text="Save Limit",
            font=FONTS["body_bold"],
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            height=35,
            command=self._on_save_budget
        )
        self.btn_save.pack(side="left")
        
        # Status/Feedback Label
        self.status_label = ctk.CTkLabel(
            self.budget_card,
            text="",
            font=FONTS["small_bold"],
            anchor="w"
        )
        self.status_label.grid(row=3, column=0, padx=20, pady=(0, 20), sticky="w")

    def _build_theme_settings_card(self):
        """Builds the frame section to toggle visual light/dark personalization modes."""
        self.theme_card = ctk.CTkFrame(
            self,
            corner_radius=12,
            border_width=1,
            border_color=(COLORS["border_light"], COLORS["border_dark"]),
            fg_color=(COLORS["card_light"], COLORS["card_dark"])
        )
        self.theme_card.grid(row=2, column=0, padx=0, pady=0, sticky="ew")
        self.theme_card.grid_columnconfigure(0, weight=1)
        
        # Header title
        self.lbl_t_title = ctk.CTkLabel(
            self.theme_card,
            text="Theme & Appearance Personalization",
            font=FONTS["subheader"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"])
        )
        self.lbl_t_title.grid(row=0, column=0, padx=20, pady=(20, 4), sticky="w")
        
        # Subtitle description
        self.lbl_t_desc = ctk.CTkLabel(
            self.theme_card,
            text="Customize the visual experience of your dashboard tracker. Select a preferred dark, light, or system sync mode.",
            font=FONTS["body"],
            text_color=(COLORS["text_muted_light"], COLORS["text_muted_dark"]),
            justify="left",
            wraplength=600
        )
        self.lbl_t_desc.grid(row=1, column=0, padx=20, pady=(0, 16), sticky="w")
        
        # Dropdown options
        self.theme_frame = ctk.CTkFrame(self.theme_card, fg_color="transparent")
        self.theme_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="w")
        
        self.theme_var = ctk.StringVar(value=ctk.get_appearance_mode())
        self.theme_menu = ctk.CTkOptionMenu(
            self.theme_frame,
            values=["System", "Dark", "Light"],
            variable=self.theme_var,
            font=FONTS["body"],
            height=35,
            fg_color=(COLORS["card_light"], COLORS["card_dark"]),
            button_color=COLORS["primary"],
            button_hover_color=COLORS["primary_hover"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"]),
            command=self._on_theme_selection_changed
        )
        self.theme_menu.pack(side="left")

    def refresh(self):
        """Loads and pre-fills current active settings configuration."""
        current_budget = self.controller.get_budget()
        self.budget_entry.delete(0, "end")
        self.budget_entry.insert(0, f"{current_budget:.2f}")
        
        # Sync the dropdown visual selector
        self.theme_var.set(ctk.get_appearance_mode())
        
        # Reset visual status
        self.status_label.configure(text="")

    def _on_save_budget(self):
        """Performs form check and saves budget limit to SQLite via the controller."""
        budget_str = self.budget_entry.get().strip()
        try:
            budget_val = float(budget_str)
            if budget_val < 0:
                raise ValueError("Limit must be positive")
        except ValueError:
            self.status_label.configure(
                text="Error: Enter a valid positive budget amount (e.g. 1000.00).",
                text_color=COLORS["expense"]
            )
            return
            
        success, message = self.controller.update_budget(budget_val)
        
        if success:
            self.status_label.configure(text=message, text_color=COLORS["income"])
            self.on_theme_changed()  # Notify MainWindow to refresh other tabs in sync!
        else:
            self.status_label.configure(text=message, text_color=COLORS["expense"])

    def _on_theme_selection_changed(self, choice: str):
        """Updates CustomTkinter global theme, calls callbacks to redraw charts."""
        ctk.set_appearance_mode(choice)
        
        # Triggers dynamic parent redraws to match background colors
        self.on_theme_changed()
