"""
Configuration settings and design token palette for the Finances - Desktop Smart Finance Tracker.
"""

import os
import sys

# App metadata
APP_NAME = "Finances - Desktop Smart Finance Tracker"
VERSION = "1.0.0"

# File system paths
# Save DB in the workspace directory or user's app data directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "finance_tracker.db")

# Supported transaction categories
CATEGORIES = [
    "Food",
    "Rent",
    "Utilities",
    "Entertainment",
    "Salary",
    "Investment",
    "Other"
]

# Color Palette (HEX tokens matching premium modern slate UI)
COLORS = {
    # System themes (CustomTkinter uses "dark" or "light")
    "primary": "#6366f1",         # Indigo accent
    "primary_hover": "#4f46e5",   # Deeper Indigo
    
    # Financial state colors
    "income": "#10b981",          # Emerald Green
    "expense": "#f43f5e",         # Rose Red
    "balance": "#3b82f6",         # Sky Blue
    
    # Alert & Alert Banner colors
    "warning": "#f59e0b",         # Amber Yellow
    "warning_hover": "#d97706",
    
    # Background and card colors (Dark/Light mode pairs)
    "bg_dark": "#0f172a",         # Slate 900
    "bg_light": "#f8fafc",        # Slate 50
    
    "card_dark": "#1e293b",       # Slate 800
    "card_light": "#ffffff",      # White card
    
    "border_dark": "#334155",     # Slate 700
    "border_light": "#e2e8f0",    # Slate 200
    
    "text_primary_dark": "#f8fafc",  # Slate 50
    "text_primary_light": "#0f172a", # Slate 900
    
    "text_muted_dark": "#94a3b8",    # Slate 400
    "text_muted_light": "#64748b",   # Slate 500
}

# Typography
FONTS = {
    "title": ("Outfit", 24, "bold"),
    "header": ("Outfit", 18, "bold"),
    "subheader": ("Outfit", 14, "bold"),
    "body": ("Inter", 12, "normal"),
    "body_bold": ("Inter", 12, "bold"),
    "small": ("Inter", 10, "normal"),
    "small_bold": ("Inter", 10, "bold"),
}
