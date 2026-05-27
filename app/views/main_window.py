"""
Main Window View coordinating sidebar navigation and switching sub-frames.
"""

import customtkinter as ctk
from app.config import APP_NAME, COLORS, FONTS
from app.views.dashboard_frame import DashboardFrame
from app.views.transaction_frame import TransactionFrame
from app.views.settings_frame import SettingsFrame

class MainWindow(ctk.CTk):
    """The master GUI application window displaying the sidebar navigation and viewport."""
    
    def __init__(self, controller, **kwargs):
        super().__init__(**kwargs)
        self.controller = controller
        
        # Configure Window
        self.title(APP_NAME)
        self.geometry("1100x680")
        self.minimum_size = (950, 600)
        self.minsize(950, 600)
        
        # Set dark theme as default
        ctk.set_default_color_theme("blue")
        
        # Configure Grid Layout (Sidebar column 0, Workspace column 1)
        self.grid_columnconfigure(0, weight=0, minsize=220)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create UI components
        self._build_sidebar()
        self._build_workspace()
        
        # Select default frame (Dashboard)
        self._select_tab("dashboard")
        
    def _build_sidebar(self):
        """Assembles the sidebar logo and navigation buttons."""
        self.sidebar = ctk.CTkFrame(
            self,
            corner_radius=0,
            border_width=0,
            fg_color=(COLORS["card_light"], COLORS["card_dark"])
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(4, weight=1)  # Spacer bottom
        
        # App Logo & Branding
        self.brand_lbl = ctk.CTkLabel(
            self.sidebar,
            text="💳 FINANCES",
            font=("Outfit", 20, "bold"),
            text_color=(COLORS["primary"], COLORS["primary"])
        )
        self.brand_lbl.grid(row=0, column=0, padx=20, pady=(28, 28), sticky="w")
        
        # Sidebar Nav Buttons
        self.nav_buttons = {}
        
        navs = [
            ("dashboard", "📊  Dashboard", 1),
            ("transactions", "📝  Transactions", 2),
            ("settings", "⚙️  Settings", 3)
        ]
        
        for name, text, r_idx in navs:
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                font=FONTS["body_bold"],
                anchor="w",
                height=42,
                corner_radius=8,
                fg_color="transparent",
                text_color=(COLORS["text_muted_light"], COLORS["text_muted_dark"]),
                hover_color=(COLORS["border_light"], COLORS["border_dark"]),
                command=lambda n=name: self._select_tab(n)
            )
            btn.grid(row=r_idx, column=0, padx=12, pady=4, sticky="ew")
            self.nav_buttons[name] = btn
            
        # Footer label showing version
        self.footer_lbl = ctk.CTkLabel(
            self.sidebar,
            text="Desktop Tracker v1.0",
            font=FONTS["small"],
            text_color=(COLORS["text_muted_light"], COLORS["text_muted_dark"])
        )
        self.footer_lbl.grid(row=5, column=0, padx=20, pady=16, sticky="ew")

    def _build_workspace(self):
        """Creates the viewport container and pre-instantiates sub-frames."""
        self.workspace = ctk.CTkFrame(self, fg_color="transparent")
        self.workspace.grid(row=0, column=1, padx=28, pady=28, sticky="nsew")
        
        self.workspace.grid_columnconfigure(0, weight=1)
        self.workspace.grid_rowconfigure(0, weight=1)
        
        # Instantiate sub-frames (views are retained, not re-created)
        self.dashboard_frame = DashboardFrame(self.workspace, self.controller)
        
        # Transaction view gets self._sync_all_views callback hook
        self.transaction_frame = TransactionFrame(
            self.workspace,
            self.controller,
            on_data_changed_callback=self._sync_all_views
        )
        
        # Settings view gets self._sync_all_views callback hook
        self.settings_frame = SettingsFrame(
            self.workspace,
            self.controller,
            on_theme_changed_callback=self._sync_all_views
        )
        
        self.frames = {
            "dashboard": self.dashboard_frame,
            "transactions": self.transaction_frame,
            "settings": self.settings_frame
        }
        
        self.current_frame_name = None

    def _select_tab(self, name: str):
        """Hides the current view frame and displays the selected tab frame."""
        if self.current_frame_name == name:
            return
            
        # 1. Hide active frame if any
        if self.current_frame_name:
            self.frames[self.current_frame_name].grid_forget()
            
            # Reset visual style of previous active nav button
            self.nav_buttons[self.current_frame_name].configure(
                fg_color="transparent",
                text_color=(COLORS["text_muted_light"], COLORS["text_muted_dark"])
            )
            
        # 2. Show selected frame
        self.frames[name].grid(row=0, column=0, sticky="nsew")
        self.current_frame_name = name
        
        # 3. Highlight selected button
        self.nav_buttons[name].configure(
            fg_color=COLORS["primary"],
            text_color="#ffffff"  # White text inside indigo highlights
        )
        
        # 4. Refresh selected frame data
        self.frames[name].refresh()

    def _sync_all_views(self):
        """Cross-view synchronization hook. Forces all views to pull the latest SQLite updates."""
        # Refresh current frames dynamically
        self.dashboard_frame.refresh()
        self.transaction_frame.refresh()
        self.settings_frame.refresh()
