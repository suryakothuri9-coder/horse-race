# 🐎 UK Racing Predictor

A smart, data-driven application for analyzing UK Horse and Greyhound racing.

## 🎯 The Logic & Strategy

The application uses a sophisticated **Race Analyst Engine** (`src/models/analyst.py`) to generate win probabilities.

### 1. Comparative Analysis (Normalization)
Unlike simple predictors that look at horses in isolation, this system analyzes the **entire race as a group**.
- It calculates a score for every runner.
- It normalizes these scores so that the total probability for the race sums to **100%**.
- This means if a race has 3 strong favorites, their probabilities will be split accurately (e.g., 30%, 28%, 25%) rather than all showing 90%.

### 2. Deep Form Analysis
- **Recency Bias**: Recent runs are weighted more heavily (last run = 3x weight, 5th last run = 1x weight).
- **Placement Scoring**: Points are awarded for 1st (10pts), 2nd (7pts), 3rd (5pts).

### 3. Contextual Data
- **Course & Distance**: Runners get a bonus if they are a proven "Course Winner" or "Distance Winner".
- **Fitness**: The system checks `days_since_last_run`. Runners returning from long breaks (>100 days) are penalized.
- **Trap Bias (Greyhounds)**: Inner traps (Trap 1) get a statistical boost based on standard track geometry.
- **Jockey/Trainer**: Premium jockeys (e.g., Ryan Moore) trigger a bonus.

---

## ⚠️ Simulation Mode vs. Live Data

### Why am I seeing "Simulation Mode"?
The app connects to **The Racing API**.
- Your current API Key is **Valid** (Authentication works!).
- However, the live `racecards` endpoint requires a **Basic Plan (£27.99/mo)** subscription.
- Since you are on the **Free Tier**, the app automatically switches to **Simulation Mode**.

**Simulation Mode** generates high-quality, realistic race data with consistent logic, allowing you to use and test the full application without paying.

To enable Live Data:
1.  Subscribe to the "Basic Plan" on [TheRacingAPI.com](https://theracingapi.com/).
2.  Restart the app. It will automatically detect the plan and switch to live data.

---

## 🚀 How to Run

### 1. Requirements
- Python 3.8+
- An internet connection

### 2. Setup
```bash
# Install dependencies
pip install -r requirements.txt
```

### 3. Running the App
```bash
# Start the server
python3 main.py
```
p
- The server will start at **http://0.0.0.0:8000**
- Access the dashboard in your browser at **[http://localhost:8000](http://localhost:8000)**

### 4. Updating Data
- Click the **"Refresh"** button on the dashboard to trigger data ingestion.
- Or run purely via command line:
```bash
curl -X POST http://localhost:8000/api/ingest
```

## 📁 Project Structure
- `src/models/analyst.py`: The brain of the operation (Prediction Logic).
- `src/data/ingestor_base.py`: Handles API connection and Mock fallback.
- `main.py`: The web server and database manager.
- `src/web/templates/index.html`: The frontend dashboard.
