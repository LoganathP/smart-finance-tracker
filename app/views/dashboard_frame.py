"""
Dashboard View displaying financial KPIs, a visual budget progress bar, and a Matplotlib Donut Chart.
"""

import customtkinter as ctk
from datetime import datetime
import matplotlib
matplotlib.use("TkAgg")  # Set TkAgg backend for Tkinter embedding
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

from app.config import COLORS, FONTS
from app.views.components.card import KPICard
from app.views.components.warning_banner import WarningBanner

class DashboardFrame(ctk.CTkFrame):
    """The central dashboard displaying stats, donut expense breakdown, and budget usage progress."""
    
    def __init__(self, master, controller, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.controller = controller
        
        # Grid Configuration
        self.grid_columnconfigure((0, 1), weight=2)
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(3, weight=1)  # Bottom chart row expands
        
        # Keep track of active components
        self.alert_banner = None
        self.chart_canvas = None
        self.chart_fig = None
        
        # Build UI layout
        self._create_header()
        self._create_kpis()
        self._create_details_panel()
        
        # Initial statistics update
        self.refresh()
        
    def _create_header(self):
        """Creates the header section of the dashboard."""
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, columnspan=3, padx=0, pady=(0, 16), sticky="ew")
        
        self.title_label = ctk.CTkLabel(
            self.header_frame,
            text="Financial Overview",
            font=FONTS["title"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"])
        )
        self.title_label.pack(side="left", anchor="w")
        
        current_month_str = datetime.today().strftime("%B %Y")
        self.date_label = ctk.CTkLabel(
            self.header_frame,
            text=current_month_str,
            font=FONTS["body_bold"],
            text_color=(COLORS["text_muted_light"], COLORS["text_muted_dark"])
        )
        self.date_label.pack(side="right", anchor="e")

    def _create_kpis(self):
        """Creates the 3 KPI metric cards."""
        self.kpi_container = ctk.CTkFrame(self, fg_color="transparent")
        self.kpi_container.grid(row=2, column=0, columnspan=3, padx=0, pady=(0, 16), sticky="ew")
        
        self.kpi_container.grid_columnconfigure((0, 1, 2), weight=1)
        
        self.card_balance = KPICard(self.kpi_container, title="Net Balance", value=0.0, accent_color=COLORS["balance"])
        self.card_balance.grid(row=0, column=0, padx=(0, 8), sticky="ew")
        
        self.card_income = KPICard(self.kpi_container, title="Total Income", value=0.0, accent_color=COLORS["income"])
        self.card_income.grid(row=0, column=1, padx=8, sticky="ew")
        
        self.card_expense = KPICard(self.kpi_container, title="Total Expenses", value=0.0, accent_color=COLORS["expense"])
        self.card_expense.grid(row=0, column=2, padx=(8, 0), sticky="ew")

    def _create_details_panel(self):
        """Creates the bottom panel containing the Donut Chart and the Budget ceiling tracking card."""
        # 1. Donut Chart Frame (spans column 0 & 1)
        self.chart_card = ctk.CTkFrame(
            self,
            corner_radius=12,
            border_width=1,
            border_color=(COLORS["border_light"], COLORS["border_dark"]),
            fg_color=(COLORS["card_light"], COLORS["card_dark"])
        )
        self.chart_card.grid(row=3, column=0, columnspan=2, padx=(0, 8), pady=(0, 10), sticky="nsew")
        self.chart_card.grid_columnconfigure(0, weight=1)
        self.chart_card.grid_rowconfigure(1, weight=1)
        
        self.chart_title = ctk.CTkLabel(
            self.chart_card,
            text="Expense Breakdown By Category",
            font=FONTS["subheader"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"])
        )
        self.chart_title.grid(row=0, column=0, padx=16, pady=(16, 4), sticky="w")
        
        # Inner frame where matplotlib is packed
        self.chart_plot_frame = ctk.CTkFrame(self.chart_card, fg_color="transparent")
        self.chart_plot_frame.grid(row=1, column=0, padx=16, pady=(4, 16), sticky="nsew")
        
        # 2. Budget Ceiling Progress Frame (column 2)
        self.budget_card = ctk.CTkFrame(
            self,
            corner_radius=12,
            border_width=1,
            border_color=(COLORS["border_light"], COLORS["border_dark"]),
            fg_color=(COLORS["card_light"], COLORS["card_dark"])
        )
        self.budget_card.grid(row=3, column=2, padx=(8, 0), pady=(0, 10), sticky="nsew")
        self.budget_card.grid_columnconfigure(0, weight=1)
        
        self.budget_title = ctk.CTkLabel(
            self.budget_card,
            text="Budget Progress",
            font=FONTS["subheader"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"])
        )
        self.budget_title.grid(row=0, column=0, padx=16, pady=(16, 4), sticky="w")
        
        # Spent text indicator
        self.budget_spent_label = ctk.CTkLabel(
            self.budget_card,
            text="Spent: $0.00 / $0.00",
            font=FONTS["body_bold"],
            text_color=(COLORS["text_primary_light"], COLORS["text_primary_dark"]),
            anchor="w"
        )
        self.budget_spent_label.grid(row=1, column=0, padx=16, pady=12, sticky="ew")
        
        # CTk Progressbar
        self.budget_progressbar = ctk.CTkProgressBar(self.budget_card, height=12, corner_radius=6)
        self.budget_progressbar.grid(row=2, column=0, padx=16, pady=8, sticky="ew")
        self.budget_progressbar.set(0.0)
        
        # Percent indicator
        self.budget_percent_label = ctk.CTkLabel(
            self.budget_card,
            text="0% of monthly ceiling spent",
            font=FONTS["small"],
            text_color=(COLORS["text_muted_light"], COLORS["text_muted_dark"]),
            anchor="w"
        )
        self.budget_percent_label.grid(row=3, column=0, padx=16, pady=(2, 16), sticky="ew")

    def refresh(self):
        """Fetches latest DB numbers via the controller and updates the entire dashboard visual state."""
        data = self.controller.get_dashboard_data()
        
        # 1. Update KPIs
        self.card_balance.update_value(data["total_balance"])
        self.card_income.update_value(data["total_income"])
        self.card_expense.update_value(data["total_expense"])
        
        # 2. Manage Warning Banner
        if data["alert_active"]:
            if not self.alert_banner:
                self.alert_banner = WarningBanner(self, message=data["alert_message"])
                self.alert_banner.grid(row=1, column=0, columnspan=3, padx=0, pady=(0, 16), sticky="ew")
            else:
                self.alert_banner.update_message(data["alert_message"])
        else:
            if self.alert_banner:
                self.alert_banner.grid_forget()
                self.alert_banner = None
                
        # 3. Update Budget Progress Card
        limit = data["budget_ceiling"]
        spent = data["total_expense"]
        percent = data["alert_percentage"]
        
        self.budget_spent_label.configure(text=f"Spent: ${spent:,.2f} / ${limit:,.2f}")
        
        # Determine Progress bar fill color based on threshold (emerald / amber / rose)
        # We can cap the progress percentage to 1.0 (100%) for progress bar
        progress_val = min(percent / 100.0, 1.0) if limit > 0 else 0.0
        self.budget_progressbar.set(progress_val)
        
        if percent >= 80.0:
            self.budget_progressbar.configure(progress_color=COLORS["expense"])  # Rose Red
        elif percent >= 50.0:
            self.budget_progressbar.configure(progress_color=COLORS["warning"])  # Amber Yellow
        else:
            self.budget_progressbar.configure(progress_color=COLORS["income"])   # Emerald Green
            
        self.budget_percent_label.configure(text=f"{percent:.1f}% of monthly ceiling spent")
        
        # 4. Redraw Matplotlib Donut Chart
        self._draw_donut_chart(data["category_expenses"])

    def _draw_donut_chart(self, category_expenses: dict):
        """Draws or redraws the Matplotlib Donut Chart, styling it dynamically based on Light/Dark mode."""
        # Clear existing canvas if any
        if self.chart_canvas:
            self.chart_canvas.get_tk_widget().destroy()
            
        # Clear/Create Figure
        plt.close("all")
        
        # Detect light/dark appearance mode
        appearance = ctk.get_appearance_mode().lower()
        is_dark = (appearance == "dark")
        
        # Extract style details
        bg_hex = COLORS["card_dark"] if is_dark else COLORS["card_light"]
        text_hex = COLORS["text_primary_dark"] if is_dark else COLORS["text_primary_light"]
        muted_hex = COLORS["text_muted_dark"] if is_dark else COLORS["text_muted_light"]
        
        # Prepare figure
        # Keep figure background transparent or matched
        self.chart_fig, ax = plt.subplots(figsize=(6, 4.2), facecolor=bg_hex)
        ax.set_facecolor(bg_hex)
        
        if not category_expenses:
            # Draw placeholder if no expenses recorded
            donut_colors = ["#334155" if is_dark else "#e2e8f0"]
            wedges, _ = ax.pie(
                [1],
                colors=donut_colors,
                wedgeprops=dict(width=0.35, edgecolor="none"),
                startangle=90
            )
            ax.text(
                0, 0,
                "No Expenses\nThis Month",
                ha="center", va="center",
                fontsize=11,
                fontweight="bold",
                color=muted_hex
            )
        else:
            # Prepare data
            categories = list(category_expenses.keys())
            amounts = list(category_expenses.values())
            
            # Premium slate-matching pie colors
            slice_colors = ["#6366f1", "#3b82f6", "#f43f5e", "#10b981", "#f59e0b", "#8b5cf6", "#ec4899", "#14b8a6"]
            # Loop slice colors to prevent indexing overflows
            slice_colors = slice_colors[:len(categories)] + [slice_colors[i % len(slice_colors)] for i in range(max(0, len(categories) - len(slice_colors)))]
            
            wedges, texts, autotexts = ax.pie(
                amounts,
                labels=categories,
                autopct="%1.1f%%",
                pctdistance=0.75,
                colors=slice_colors,
                wedgeprops=dict(width=0.4, edgecolor=bg_hex, linewidth=2),
                startangle=140,
                textprops=dict(color=text_hex, fontsize=10, fontweight="bold")
            )
            
            # Style pie labels and values
            for text in texts:
                text.set_fontsize(9)
                text.set_color(muted_hex)
            for autotext in autotexts:
                autotext.set_fontsize(8)
                autotext.set_color("#ffffff")  # White color inside slices looks best
                
        # Final adjustment
        ax.axis("equal")
        plt.tight_layout()
        
        # Embed Figure inside CustomTkinter Card
        self.chart_canvas = FigureCanvasTkAgg(self.chart_fig, master=self.chart_plot_frame)
        self.chart_canvas.draw()
        self.chart_canvas.get_tk_widget().pack(fill="both", expand=True)
