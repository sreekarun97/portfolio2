# 📈 WealthFlow - Premium Wealth Advisor & Mobile Packager

WealthFlow is a highly visual, cross-platform financial wealth management application written in pure **Python using Flet (Flutter UI)**. It is designed to run locally as a high-performance web app or desktop app, and compile directly to native **Android App Bundles (.aab)** and **Apple iOS (.ipa)** for global App Store publication.

---

## ✨ Features
1. **Premium Dark Vibe:** Modern obsidian-and-emerald UI inspired by high-end neo-banking apps.
2. **Notes & Unstructured Parsing:** Copy-paste messy text from Google Notes or Notepad, or import `.txt` logs. The app automatically extracts dates, description titles, amounts, and tags categories.
3. **Spreadsheet Importing:** Select any Excel (`.xlsx`, `.xls`) or CSV sheet. Columns are mapped automatically to build your financial dashboard.
4. **Circular Health Gauge:** Circular progress indicators grading your budget discipline (A+ to F).
5. **Real-time Charting:** Category bar representations and daily trends reflecting spending behaviors.
6. **Actionable Financial Hacks:** Smart recommendation cards flagging overspent wants and advising superstore, streaming, or transport alternatives.
7. **Compound Wealth Forecast:** Drag-and-drop savings interest rate sliders projecting capital, earned interest, and future value.
8. **App Store Publishing Console:** Ready-to-go deployment center and automated Windows PowerShell builders to generate upload keystores and output Play Store packages.

---

## 🛠️ Folder Structure
```
wealth_manager/
│
├── main.py                    # Flet UI Controller, views, tab widgets, and handlers
├── parser.py                  # Regex parsing engine for unstructured notes, CSV, and Excel
├── analyzer.py                # Budget analysis engine, 50/30/20 grading, and interest simulator
│
├── assets/                    # Assets and sample files
│   ├── sample_notes.txt       # Unstructured notepad examples for copy-pasting
│   └── sample_expenses.csv    # Spreadsheet template for testing imports
│
└── build_configs/             # Store release files and automators
    ├── requirements.txt       # Project python dependencies
    ├── pyproject.toml         # App compilation metadata (package name, version)
    ├── build_android.ps1      # PowerShell Script compiling AABs and signing keystores
    └── playstore_deploy.md    # Markdown deployment guide rendered directly in the app
```

---

## 🚀 Running Locally (Development Mode)

### Step 1: Install Dependencies
Ensure you have activated your Python environment and run:
```bash
pip install -r build_configs/requirements.txt
```

### Step 2: Launch the App
To run the app as a beautiful **native desktop window**:
```bash
python main.py
```

To run the app as a **high-performance web app** in your browser:
```bash
flet run --web main.py
```
This launches a local development server. You can immediately open, interact with, resize, and fully test the responsive mobile layout right inside Chrome, Edge, or Safari!

---

## 📦 Bundling & Publishing Globally

All files necessary for building store packages are located under the `build_configs/` directory.

### 🤖 For Android Play Store
To generate your release keys and compile an **Android App Bundle (.aab)**:
1. Open **PowerShell** as administrator.
2. Navigate to your project folder and run:
   ```powershell
   ./build_configs/build_android.ps1
   ```
3. Follow the instructions to create your cryptographic key (`upload-keystore.jks`) and build the bundle.
4. Upload the generated `.aab` (located under `build/android/`) to your Google Play Console!
5. Read [build_configs/playstore_deploy.md](file:///d:/Protfolio_agy/wealth_manager/build_configs/playstore_deploy.md) for navigating Google's new **20 Testers closed-track requirement**.

### 🍏 For Apple App Store
1. Move the codebase to a **macOS** computer with Xcode installed.
2. Run:
   ```bash
   flet build ipa
   ```
3. Upload the resulting `.ipa` using Xcode Transporter to App Store Connect.
