# CropVision – Smart Farming Decision Support System

CropVision is a full-stack college societal web application built with **Python (Flask + SQLAlchemy + SQLite)** and **HTML5 / CSS3 / JavaScript / Bootstrap 5** to support Indian farmers with personalised, multilingual farming decisions.

## Implemented Features
- **Multilingual Authentication (English / ಕನ್ನಡ / हिन्दी)**: Language selection is available exclusively on the Login & Registration pages and saved to each farmer's SQLite profile.
- **Personalised Farmer Home & Dashboard**: Displays farmer location, saved crops, recommendation count, recent expenses, farm diary reminders, and local weather summary.
- **Smart Crop Recommendation Engine**:
  - **Simple Mode** (3-step farmer-friendly wizard supporting "Not sure / Skip")
  - **Advanced Mode** (Soil pH, N, P, K, temperature, humidity, rainfall + reference `scikit-learn` RandomForest similarity)
  - Crop comparison modal, bookmarking, print view, `.txt` summary download, and 17-section crop guides.
- **Local Weather Information**: Uses the **Open-Meteo** API with dated local caching and honest offline unavailability messaging (never invents weather).
- **Crop Health Assistant**: Secure leaf photo upload (`.png`, `.jpg`, `.jpeg`, `.webp`, max 5 MB) with a clearly labelled *Demonstration Visual Inspection* check and safe agricultural care guidance.
- **Expense & Profit Calculator**: Calculates total cost, cost per acre/hectare, break-even price, and price-scenario profit/loss with Chart.js breakdown.
- **Market Price Information**: Clearly labelled sample/demonstration mandi prices modeled on AGMARKNET / e-NAM with trend chart and official portal links.
- **Soil Report Assistant**: Extracts pH/N/P/K from readable `.txt`/text-PDF files when available and lets farmers review, manually enter, and confirm soil values.
- **Farming Knowledge Centre, Farm Diary & Reminders, My Farm History, About Us & Contact Support**.

## Running Locally on Windows 11 (VS Code)
1. Open the `CropVision` folder in VS Code (`File` → `Open Folder...`).
2. Open the VS Code terminal (`Ctrl + ~`) and create/activate a virtual environment (if `venv` is not present):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Run the application:
   ```powershell
   python app.py
   ```
4. Open `http://127.0.0.1:5000` in your browser.
   - **Demo Farmer Account**: Mobile `9876543210` | Password `farmer123`

## Running Automated Tests
```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```
