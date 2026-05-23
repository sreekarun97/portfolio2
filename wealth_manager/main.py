import flet as ft
import datetime
import os
from parser import parse_unstructured_text, parse_excel_or_csv
from analyzer import analyze_expenses, get_actionable_suggestions, project_compound_wealth

# Standard Colors for our premium Dark UI Vibe
BG_COLOR = "#0D0E12"       # Midnight Obsidian
SURFACE_COLOR = "#181A20"  # Deep Slate Card
ACCENT_COLOR = "#00F5D4"   # Emerald Mint (Branding)
ACCENT_BG = "with_opacity(0.1, ft.colors.MINT)"
TEXT_COLOR = "#FFFFFF"     # Ice White
MUTED_TEXT = "#8E9AA6"     # Slate Gray
BORDER_COLOR = "#2D313D"   # Soft metallic border

# Initial Mock database to WOW the user on first launch
INITIAL_INCOME = 5000.0
INITIAL_EXPENSES = [
    {"date": "2026-05-23", "description": "Luxury Apartment Rent", "amount": 1600.0, "category": "Utilities & Housing"},
    {"date": "2026-05-22", "description": "Organic Groceries (Whole Foods)", "amount": 420.0, "category": "Groceries"},
    {"date": "2026-05-21", "description": "High-End Steakhouse Dinner", "amount": 280.0, "category": "Eating Out"},
    {"date": "2026-05-20", "description": "Uber Black Trips", "amount": 140.0, "category": "Travel & Transport"},
    {"date": "2026-05-19", "description": "Amazon Shopping Spree", "amount": 680.0, "category": "Shopping"},
    {"date": "2026-05-18", "description": "Netflix + Spotify Premium + Gym", "amount": 95.0, "category": "Subscriptions"},
    {"date": "2026-05-17", "description": "Electricity & HVAC Bill", "amount": 120.0, "category": "Utilities & Housing"},
    {"date": "2026-05-16", "description": "Cocktails & Fine Dining Bistro", "amount": 270.0, "category": "Eating Out"},
]

def main(page: ft.Page):
    page.title = "WealthFlow - Premium Wealth Advisor"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = BG_COLOR
    
    # Enable Outfit font from Google Fonts for ultimate typography look
    page.fonts = {
        "Outfit": "https://github.com/google/fonts/raw/main/ofl/outfit/Outfit%5Bwght%5D.ttf"
    }
    page.theme = ft.Theme(font_family="Outfit")
    
    # Responsive page settings
    page.window_width = 430
    page.window_height = 880
    page.scroll = ft.ScrollMode.ADAPTIVE

    # Application State
    state = {
        "income": INITIAL_INCOME,
        "expenses": list(INITIAL_EXPENSES),
        "selected_files": []
    }

    # Recalculate analysis
    def get_analysis():
        return analyze_expenses(state["expenses"], state["income"])

    # UI Refresh Hook
    def refresh_ui():
        # Update Dashboard
        analysis = get_analysis()
        update_dashboard_view(analysis)
        update_importer_view()
        update_advisor_view(analysis)
        page.update()

    # --- TOP MENU BAR ---
    logo_icon = ft.Icon(ft.icons.MONETIZATION_ON_ROUNDED, color=ACCENT_COLOR, size=28)
    app_title = ft.Text("WEALTHFLOW", size=22, weight=ft.FontWeight.BOLD, color=TEXT_COLOR, letter_spacing=1.5)
    app_subtitle = ft.Text("V1.0.0 Global Release", size=10, color=ACCENT_COLOR, weight=ft.FontWeight.W_300)
    
    header_row = ft.Container(
        content=ft.Row(
            controls=[
                ft.Row([logo_icon, app_title]),
                app_subtitle
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        ),
        padding=ft.padding.only(left=20, right=20, top=15, bottom=10),
        bgcolor=BG_COLOR
    )

    # --- VIEW ELEMENTS CONTAINERS ---
    dashboard_container = ft.Column(spacing=15, scroll=ft.ScrollMode.ALWAYS, expand=True)
    importer_container = ft.Column(spacing=15, scroll=ft.ScrollMode.ALWAYS, expand=True)
    advisor_container = ft.Column(spacing=15, scroll=ft.ScrollMode.ALWAYS, expand=True)
    deployer_container = ft.Column(spacing=15, scroll=ft.ScrollMode.ALWAYS, expand=True)

    # --- WIDGET CREATORS ---
    
    # 1. Circular gauge card for financial health
    health_grade_text = ft.Text("", size=48, weight=ft.FontWeight.BOLD)
    health_status_text = ft.Text("", size=18, weight=ft.FontWeight.W_600)
    health_score_bar = ft.ProgressBar(width=150, color=ACCENT_COLOR, bgcolor=BORDER_COLOR, height=10, value=0.8)

    health_card = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    [
                        ft.Icon(ft.icons.LEADERBOARD_ROUNDED, color=ACCENT_COLOR, size=20),
                        ft.Text("FINANCIAL HEALTH INDEX", size=12, weight=ft.FontWeight.BOLD, color=MUTED_TEXT, letter_spacing=1)
                    ],
                    alignment=ft.MainAxisAlignment.CENTER
                ),
                ft.Column(
                    controls=[
                        health_grade_text,
                        health_status_text,
                        health_score_bar
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=5
                )
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER
        ),
        bgcolor=SURFACE_COLOR,
        padding=18,
        border_radius=16,
        border=ft.border.all(1, BORDER_COLOR)
    )

    # 2. Income/Expense Stats Row
    income_display = ft.Text("", size=18, weight=ft.FontWeight.BOLD, color=ft.colors.LIGHT_BLUE_ACCENT_400)
    expense_display = ft.Text("", size=18, weight=ft.FontWeight.BOLD, color=ft.colors.RED_ACCENT_400)
    savings_display = ft.Text("", size=18, weight=ft.FontWeight.BOLD, color=ft.colors.GREEN_ACCENT_400)

    stats_row = ft.Row(
        controls=[
            ft.Container(
                content=ft.Column([
                    ft.Text("Net Income", size=11, color=MUTED_TEXT),
                    income_display
                ], spacing=3),
                bgcolor=SURFACE_COLOR, padding=12, border_radius=12, expand=1, border=ft.border.all(1, BORDER_COLOR)
            ),
            ft.Container(
                content=ft.Column([
                    ft.Text("Total Spent", size=11, color=MUTED_TEXT),
                    expense_display
                ], spacing=3),
                bgcolor=SURFACE_COLOR, padding=12, border_radius=12, expand=1, border=ft.border.all(1, BORDER_COLOR)
            ),
            ft.Container(
                content=ft.Column([
                    ft.Text("Savings Rate", size=11, color=MUTED_TEXT),
                    savings_display
                ], spacing=3),
                bgcolor=SURFACE_COLOR, padding=12, border_radius=12, expand=1, border=ft.border.all(1, BORDER_COLOR)
            )
        ]
    )

    # 3. Native Visual Category Bar Chart representation
    category_chart_list = ft.Column(spacing=10)
    chart_card = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row([
                    ft.Icon(ft.icons.PIE_CHART_ROUNDED, color=ACCENT_COLOR, size=18),
                    ft.Text("SPENDING BY CATEGORY", size=12, weight=ft.FontWeight.BOLD, color=MUTED_TEXT, letter_spacing=1)
                ]),
                ft.Divider(color=BORDER_COLOR, height=10),
                category_chart_list
            ]
        ),
        bgcolor=SURFACE_COLOR,
        padding=16,
        border_radius=16,
        border=ft.border.all(1, BORDER_COLOR)
    )

    # 4. Alerts & Insights List
    alerts_list = ft.Column(spacing=8)
    alerts_card = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row([
                    ft.Icon(ft.icons.NOTIFICATIONS_ACTIVE_ROUNDED, color=ft.colors.AMBER_400, size=18),
                    ft.Text("REAL-TIME BUDGET ALERTS", size=12, weight=ft.FontWeight.BOLD, color=MUTED_TEXT, letter_spacing=1)
                ]),
                ft.Divider(color=BORDER_COLOR, height=10),
                alerts_list
            ]
        ),
        bgcolor=SURFACE_COLOR,
        padding=16,
        border_radius=16,
        border=ft.border.all(1, BORDER_COLOR)
    )

    # Refresh Dashboard
    def update_dashboard_view(analysis):
        # Grade and status
        health_grade_text.value = analysis["grade"]
        if analysis["color"] == "emerald" or analysis["color"] == "green":
            health_grade_text.color = ft.colors.GREEN_ACCENT_400
        elif analysis["color"] == "amber":
            health_grade_text.color = ft.colors.AMBER_400
        elif analysis["color"] == "orange":
            health_grade_text.color = ft.colors.ORANGE_400
        else:
            health_grade_text.color = ft.colors.RED_ACCENT_400
            
        health_status_text.value = f"{analysis['status']} (Score: {analysis['score']}/100)"
        health_score_bar.value = analysis["score"] / 100.0
        health_score_bar.color = health_grade_text.color

        # Financial values
        income_display.value = f"${state['income']:.0f}"
        expense_display.value = f"${analysis['total_spent']:.0f}"
        savings_display.value = f"{analysis['savings_rate']:.1f}%"

        # Chart rods
        category_chart_list.controls.clear()
        totals = analysis["category_totals"]
        max_spent = max(totals.values()) if totals else 1.0
        
        sorted_categories = sorted(totals.items(), key=lambda x: x[1], reverse=True)
        for cat, amt in sorted_categories:
            pct = (amt / state["income"]) * 100
            ratio = amt / max_spent
            
            # Choose bar color
            bar_color = ACCENT_COLOR
            if cat in NEEDS_CATEGORIES:
                bar_color = ft.colors.LIGHT_BLUE_ACCENT_400
            elif amt > state["income"] * 0.10: # high wants spending
                bar_color = ft.colors.ORANGE_300

            category_chart_list.controls.append(
                ft.Column([
                    ft.Row([
                        ft.Text(cat, size=12, weight=ft.FontWeight.W_500, color=TEXT_COLOR),
                        ft.Text(f"${amt:.2f} ({pct:.1f}%)", size=11, color=MUTED_TEXT)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Row([
                        ft.Container(
                            width=300 * ratio,
                            height=8,
                            bgcolor=bar_color,
                            border_radius=4,
                        ),
                        ft.Container(
                            width=300 * (1 - ratio),
                            height=8,
                            bgcolor=BORDER_COLOR,
                            border_radius=4,
                        )
                    ], spacing=0)
                ], spacing=3)
            )
            
        if not sorted_categories:
            category_chart_list.controls.append(
                ft.Text("No expenses found. Paste text or upload a file under 'Importer' to see analysis!", size=13, color=MUTED_TEXT, italic=True)
            )

        # Alerts
        alerts_list.controls.clear()
        for a in analysis["alerts"]:
            icon_color = ft.colors.RED_ACCENT_400
            icon = ft.icons.DANGEROUS_ROUNDED
            bg_card = "#2A181D" if a["type"] == "warning" else "#2C2018"
            card_border = ft.colors.RED_ACCENT_700 if a["type"] == "warning" else ft.colors.AMBER_700

            if a["type"] == "success":
                icon = ft.icons.CHECK_CIRCLE_ROUNDED
                icon_color = ft.colors.GREEN_ACCENT_400
                bg_card = "#162520"
                card_border = ft.colors.GREEN_ACCENT_700
            elif a["type"] == "caution":
                icon = ft.icons.WARNING_ROUNDED
                icon_color = ft.colors.AMBER_400
                
            alerts_list.controls.append(
                ft.Container(
                    content=ft.Row([
                        ft.Icon(icon, color=icon_color, size=24),
                        ft.VerticalDivider(width=10, color=BORDER_COLOR),
                        ft.Column([
                            ft.Text(a["title"], size=13, weight=ft.FontWeight.BOLD, color=TEXT_COLOR),
                            ft.Text(a["message"], size=11, color=MUTED_TEXT, max_lines=2, expand=True)
                        ], expand=True, spacing=2)
                    ]),
                    bgcolor=bg_card,
                    padding=10,
                    border_radius=10,
                    border=ft.border.all(1, card_border)
                )
            )

    # --- TAB 2: IMPORTER MODULE ---
    paste_field = ft.TextField(
        label="Copy-Paste Google Notes or Notepad raw expense strings",
        placeholder="Example:\nRent - 1600\nOrganic Groceries $420\nSteakhouse Dinner: 280\n2026-05-20 Uber trips $140\nAmazon shopping 680\nNetflix + Gym - 95",
        multiline=True,
        min_lines=6,
        max_lines=8,
        bgcolor=BG_COLOR,
        border_color=BORDER_COLOR,
        label_style=ft.TextStyle(color=MUTED_TEXT),
        hint_style=ft.TextStyle(color=MUTED_TEXT),
        color=TEXT_COLOR,
        text_size=12
    )

    income_input = ft.TextField(
        label="Your Net Monthly Income ($)",
        value=str(INITIAL_INCOME),
        width=180,
        bgcolor=BG_COLOR,
        border_color=BORDER_COLOR,
        color=TEXT_COLOR,
        text_size=13
    )

    def on_paste_submit(e):
        if not paste_field.value.strip():
            return
        try:
            parsed = parse_unstructured_text(paste_field.value)
            state["expenses"] = parsed
            state["income"] = float(income_input.value) if income_input.value else INITIAL_INCOME
            refresh_ui()
            page.show_snack_bar(ft.SnackBar(content=ft.Text(f"Successfully parsed {len(parsed)} expenses from notes!"), bgcolor=ft.colors.GREEN_ACCENT_700))
            paste_field.value = ""
        except Exception as ex:
            page.show_snack_bar(ft.SnackBar(content=ft.Text(f"Error parsing text: {ex}"), bgcolor=ft.colors.RED_ACCENT_700))

    paste_btn = ft.ElevatedButton(
        text="Analyze & Load Notes",
        icon=ft.icons.PLAY_ARROW_ROUNDED,
        bgcolor=ACCENT_COLOR,
        color=BG_COLOR,
        on_click=on_paste_submit
    )

    # File uploader logic
    def on_file_picked(e: ft.FilePickerResultEvent):
        if not e.files:
            return
        
        # Load the file content
        file = e.files[0]
        try:
            file_path = file.path
            # Since Flet web picker returns bytes or path
            if file_path:
                with open(file_path, "rb") as f:
                    content = f.read()
                parsed = parse_excel_or_csv(content, file.name)
                state["expenses"] = parsed
                state["income"] = float(income_input.value) if income_input.value else INITIAL_INCOME
                refresh_ui()
                page.show_snack_bar(ft.SnackBar(content=ft.Text(f"Loaded spreadsheet! Found {len(parsed)} expense rows."), bgcolor=ft.colors.GREEN_ACCENT_700))
            else:
                page.show_snack_bar(ft.SnackBar(content=ft.Text("Path not readable or restricted on mobile."), bgcolor=ft.colors.ORANGE_500))
        except Exception as ex:
            page.show_snack_bar(ft.SnackBar(content=ft.Text(f"Error parsing file: {ex}"), bgcolor=ft.colors.RED_ACCENT_700))

    file_picker = ft.FilePicker(on_result=on_file_picked)
    page.overlay.append(file_picker)

    upload_card = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row([
                    ft.Icon(ft.icons.FILE_UPLOAD_ROUNDED, color=ACCENT_COLOR),
                    ft.Text("IMPORT SPREADSHEETS (EXCEL / CSV)", size=12, weight=ft.FontWeight.BOLD, color=MUTED_TEXT, letter_spacing=1)
                ]),
                ft.Text("Select any expense tracker sheet from your device folders.", size=11, color=MUTED_TEXT),
                ft.ElevatedButton(
                    text="Choose Excel / CSV File",
                    icon=ft.icons.FOLDER_OPEN_ROUNDED,
                    on_click=lambda _: file_picker.pick_files(allowed_extensions=["xlsx", "xls", "csv"]),
                    color=TEXT_COLOR,
                    bgcolor=BORDER_COLOR
                )
            ]
        ),
        bgcolor=SURFACE_COLOR,
        padding=16,
        border_radius=16,
        border=ft.border.all(1, BORDER_COLOR)
    )

    raw_items_list = ft.Column(spacing=5, scroll=ft.ScrollMode.ALWAYS, height=220)

    def update_importer_view():
        raw_items_list.controls.clear()
        for idx, item in enumerate(state["expenses"]):
            raw_items_list.controls.append(
                ft.Container(
                    content=ft.Row([
                        ft.Column([
                            ft.Text(item["description"], size=12, weight=ft.FontWeight.BOLD, color=TEXT_COLOR),
                            ft.Row([
                                ft.Text(item["date"], size=10, color=MUTED_TEXT),
                                ft.Container(
                                    content=ft.Text(item["category"], size=9, color=ACCENT_COLOR, weight=ft.FontWeight.BOLD),
                                    bgcolor="#162520", padding=ft.padding.all(3), border_radius=4
                                )
                            ], spacing=5)
                        ], expand=True),
                        ft.Row([
                            ft.Text(f"${item['amount']:.2f}", size=12, weight=ft.FontWeight.BOLD, color=TEXT_COLOR),
                            ft.IconButton(
                                icon=ft.icons.DELETE_FOREVER_ROUNDED,
                                icon_color=ft.colors.RED_ACCENT_400,
                                icon_size=16,
                                on_click=lambda _, i=idx: delete_expense(i)
                            )
                        ], spacing=2)
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    bgcolor=SURFACE_COLOR,
                    padding=8,
                    border_radius=8,
                    border=ft.border.all(1, BORDER_COLOR)
                )
            )
        if not state["expenses"]:
            raw_items_list.controls.append(
                ft.Text("Transaction ledger empty.", size=12, color=MUTED_TEXT, italic=True)
            )

    def delete_expense(index):
        state["expenses"].pop(index)
        refresh_ui()

    ledger_card = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row([
                    ft.Icon(ft.icons.RECEIPT_LONG_ROUNDED, color=ACCENT_COLOR, size=18),
                    ft.Text("TRANSACTION LEDGER", size=12, weight=ft.FontWeight.BOLD, color=MUTED_TEXT, letter_spacing=1)
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Divider(color=BORDER_COLOR, height=10),
                raw_items_list
            ]
        ),
        bgcolor=SURFACE_COLOR,
        padding=16,
        border_radius=16,
        border=ft.border.all(1, BORDER_COLOR)
    )

    # --- TAB 3: SMART FINANCIAL ADVISOR & WEALTH SIMULATOR ---
    suggestions_feed = ft.Column(spacing=10)
    
    # Wealth simulator sliders & displays
    sim_deposit_slider = ft.Slider(min=50, max=3000, divisions=59, label="${value}", on_change=lambda _: run_simulation())
    sim_rate_slider = ft.Slider(min=2, max=18, divisions=16, label="{value}%", on_change=lambda _: run_simulation())
    sim_years_slider = ft.Slider(min=5, max=40, divisions=7, label="{value} Yrs", on_change=lambda _: run_simulation())
    
    sim_deposit_text = ft.Text("", size=14, weight=ft.FontWeight.BOLD, color=ACCENT_COLOR)
    sim_rate_text = ft.Text("", size=14, weight=ft.FontWeight.BOLD, color=ACCENT_COLOR)
    sim_years_text = ft.Text("", size=14, weight=ft.FontWeight.BOLD, color=ACCENT_COLOR)

    capital_invested_val = ft.Text("", size=16, weight=ft.FontWeight.BOLD, color=TEXT_COLOR)
    wealth_total_val = ft.Text("", size=22, weight=ft.FontWeight.BOLD, color=ft.colors.GREEN_ACCENT_400)
    earned_interest_val = ft.Text("", size=16, weight=ft.FontWeight.BOLD, color=ft.colors.LIGHT_BLUE_ACCENT_400)

    wealth_simulator_card = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row([
                    ft.Icon(ft.icons.TIMELINE_ROUNDED, color=ACCENT_COLOR, size=18),
                    ft.Text("COMPOUND WEALTH FORECASTER", size=12, weight=ft.FontWeight.BOLD, color=MUTED_TEXT, letter_spacing=1)
                ]),
                ft.Divider(color=BORDER_COLOR, height=10),
                
                # Input Sliders
                ft.Column([
                    ft.Row([ft.Text("Monthly Savings Input:", size=11, color=MUTED_TEXT), sim_deposit_text], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    sim_deposit_slider,
                    
                    ft.Row([ft.Text("Annual Return Rate (Interest):", size=11, color=MUTED_TEXT), sim_rate_text], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    sim_rate_slider,
                    
                    ft.Row([ft.Text("Years to Compound:", size=11, color=MUTED_TEXT), sim_years_text], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    sim_years_slider,
                ], spacing=8),
                
                ft.Divider(color=BORDER_COLOR, height=10),
                
                # Projection Outcomes
                ft.Column([
                    ft.Row([ft.Text("Total Capital Invested:", size=12, color=MUTED_TEXT), capital_invested_val], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Row([ft.Text("Compound Interest Earned:", size=12, color=MUTED_TEXT), earned_interest_val], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    ft.Container(
                        content=ft.Row([
                            ft.Text("Total Future Wealth:", size=13, weight=ft.FontWeight.BOLD, color=TEXT_COLOR),
                            wealth_total_val
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        bgcolor=BG_COLOR,
                        padding=12,
                        border_radius=8,
                        border=ft.border.all(1, BORDER_COLOR)
                    )
                ], spacing=6)
            ]
        ),
        bgcolor=SURFACE_COLOR,
        padding=16,
        border_radius=16,
        border=ft.border.all(1, BORDER_COLOR)
    )

    def update_advisor_view(analysis):
        # Category advisor suggestions
        suggestions_feed.controls.clear()
        suggs = get_actionable_suggestions(analysis)
        for s in suggs:
            suggestions_feed.controls.append(
                ft.Container(
                    content=ft.Column([
                        ft.Row([
                            ft.Row([
                                ft.Icon(ft.icons.LIGHTBULB_CIRCLE_ROUNDED, color=ACCENT_COLOR, size=24),
                                ft.Text(s["suggestion"], size=13, weight=ft.FontWeight.BOLD, color=TEXT_COLOR)
                            ]),
                            ft.Container(
                                content=ft.Text(f"Save ${s['saving_potential']:.0f}", size=10, color=BG_COLOR, weight=ft.FontWeight.BOLD),
                                bgcolor=ACCENT_COLOR, padding=ft.padding.symmetric(horizontal=8, vertical=4), border_radius=12
                            )
                        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                        ft.Text(s["details"], size=11, color=MUTED_TEXT, line_height=1.4)
                    ], spacing=8),
                    bgcolor=SURFACE_COLOR,
                    padding=16,
                    border_radius=14,
                    border=ft.border.all(1, BORDER_COLOR)
                )
            )

        # Sync compounding input to actual current monthly savings
        current_savings = analysis["actual_savings"]
        if current_savings < 50:
            sim_deposit_slider.value = 100
        else:
            # Snap to closest divisions
            sim_deposit_slider.value = min(3000.0, float(math.floor(current_savings / 50.0) * 50.0))
            
        sim_rate_slider.value = 8 # default 8% return
        sim_years_slider.value = 25 # default 25 years
        run_simulation()

    def run_simulation():
        deposit = sim_deposit_slider.value
        rate = sim_rate_slider.value
        years = int(sim_years_slider.value)
        
        sim_deposit_text.value = f"${deposit:.0f}/mo"
        sim_rate_text.value = f"{rate:.0f}%"
        sim_years_text.value = f"{years} Years"
        
        projections = project_compound_wealth(deposit, rate, years)
        final_year, invested, total = projections[-1]
        interest = total - invested
        
        capital_invested_val.value = f"${invested:,.2f}"
        wealth_total_val.value = f"${total:,.2f}"
        earned_interest_val.value = f"${interest:,.2f}"
        page.update()

    # --- TAB 4: PLAY STORE READY DEPLOYER GUIDE ---
    deploy_markdown = ""
    # Try reading playstore_deploy.md from build_configs or direct code
    deploy_guide_path = os.path.join(os.path.dirname(__file__), "build_configs", "playstore_deploy.md")
    if os.path.exists(deploy_guide_path):
        try:
            with open(deploy_guide_path, "r", encoding="utf-8") as f:
                deploy_markdown = f.read()
        except Exception:
            pass

    if not deploy_markdown:
        deploy_markdown = """
# WealthFlow Global Deployment
### Step-by-Step Google Play & Apple App Store Compilation Guide

Flet builds beautiful native cross-platform packages:
- **Android**: Compiles to Android App Bundle (`.aab`) for Play Store or `.apk` for local sideloading.
- **iOS**: Compiles to `.ipa` for TestFlight and App Store submission (requires macOS + Xcode).

### 🚀 Automated Keystore Signing
For Google Play, run the included `build_configs/build_android.ps1` PowerShell script. It generates a secure signing key `upload-keystore.jks` and compiles your app in a single command.

```powershell
./build_configs/build_android.ps1
```

### 📦 Key Compilation Commands
Generate release outputs manually in the console:

```bash
# Android AAB Release
flet build aab --android-signing-key-store ./upload-keystore.jks --android-signing-key-alias upload

# iOS Release (Run on Mac)
flet build ipa
```
"""

    md_viewer = ft.Markdown(
        value=deploy_markdown,
        selectable=True,
        extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
        code_theme="atom-one-dark",
        code_style=ft.TextStyle(font_family="monospace", color=ft.colors.GREEN_ACCENT_400),
    )

    deploy_guide_card = ft.Container(
        content=ft.Column([
            ft.Row([
                ft.Icon(ft.icons.ANDROID_ROUNDED, color=ACCENT_COLOR),
                ft.Text("GLOBAL PUBLICATION DASHBOARD", size=12, weight=ft.FontWeight.BOLD, color=MUTED_TEXT, letter_spacing=1)
            ]),
            ft.Divider(color=BORDER_COLOR, height=10),
            ft.Container(
                content=md_viewer,
                padding=5
            )
        ]),
        bgcolor=SURFACE_COLOR,
        padding=16,
        border_radius=16,
        border=ft.border.all(1, BORDER_COLOR)
    )

    # --- ASSEMBLE VIEWS ---
    dashboard_container.controls = [
        health_card,
        stats_row,
        chart_card,
        alerts_card
    ]

    importer_container.controls = [
        ft.Container(
            content=ft.Column([
                ft.Row([
                    ft.Icon(ft.icons.EDIT_NOTE_ROUNDED, color=ACCENT_COLOR),
                    ft.Text("GOOGLE NOTES / NOTEPAD PARSER", size=12, weight=ft.FontWeight.BOLD, color=MUTED_TEXT, letter_spacing=1)
                ]),
                paste_field,
                ft.Row([
                    income_input,
                    paste_btn
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
            ]),
            bgcolor=SURFACE_COLOR,
            padding=16,
            border_radius=16,
            border=ft.border.all(1, BORDER_COLOR)
        ),
        upload_card,
        ledger_card
    ]

    advisor_container.controls = [
        wealth_simulator_card,
        ft.Row([
            ft.Icon(ft.icons.LIGHTBULB_ROUNDED, color=ACCENT_COLOR, size=18),
            ft.Text("ONLINE SAVING SUGGESTIONS & HACKS", size=12, weight=ft.FontWeight.BOLD, color=MUTED_TEXT, letter_spacing=1)
        ]),
        suggestions_feed
    ]

    deployer_container.controls = [
        deploy_guide_card
    ]

    # --- APP NAVIGATION TABS ---
    tabs = ft.Tabs(
        selected_index=0,
        animation_duration=250,
        tabs=[
            ft.Tab(text="Analytics", icon=ft.icons.DASHBOARD_ROUNDED, content=dashboard_container),
            ft.Tab(text="Importer", icon=ft.icons.UPLOAD_FILE_ROUNDED, content=importer_container),
            ft.Tab(text="Simulator", icon=ft.icons.TIMELINE_ROUNDED, content=advisor_container),
            ft.Tab(text="Publish", icon=ft.icons.ANDROID_ROUNDED, content=deployer_container),
        ],
        expand=True,
        label_color=ACCENT_COLOR,
        unselected_label_color=MUTED_TEXT,
        indicator_color=ACCENT_COLOR,
    )

    # Add header and main responsive container to page
    page.add(
        ft.Container(
            content=ft.Column(
                controls=[
                    header_row,
                    ft.Divider(color=BORDER_COLOR, height=1),
                    tabs
                ],
                spacing=0,
                expand=True
            ),
            bgcolor=BG_COLOR,
            expand=True,
            margin=-10 # pull to full edges of phone window
        )
    )

    # Initial Refresh
    refresh_ui()

# Launch Flet App
if __name__ == "__main__":
    # Start the app. It runs locally as a native window or high-performance web app.
    # To run on web for immediate preview: flet run --web
    ft.app(target=main)
