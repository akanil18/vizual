# Data Analysis Report

Upload a CSV file and get a comprehensive data profiling report powered by **YData Profiling** and **FastAPI**.

## Project Structure

```
datavisulize/
├── backend/          # FastAPI backend
│   ├── config.py     # MongoDB URI and settings
│   ├── main.py
│   └── requirements.txt
├── frontend/         # Static HTML/CSS/JS frontend
│   ├── index.html
│   ├── style.css
│   └── script.js
└── README.md
```

## Setup

### Backend

1. Create and activate a virtual environment (recommended):

   ```bash
   cd backend
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the FastAPI server:

   ```bash
   uvicorn main:app --reload --host 127.0.0.1 --port 8000
   ```

   Access the API at `http://localhost:8000` and docs at `http://localhost:8000/docs`.

### Frontend

Serve the frontend files. Options:

**Option A – Live Server (VS Code extension)**  
Right-click `frontend/index.html` → "Open with Live Server".

**Option B – Python HTTP server**

```bash
cd frontend
python -m http.server 3000
```

Then open `http://localhost:3000` in your browser.

**Option C – Open directly**  
Open `frontend/index.html` in your browser. Some browsers may block cross-origin requests; using a local server is preferred.

## Usage

1. Start the backend (port 8000).
2. Open the frontend in a browser.
3. Upload a CSV file (drag & drop or click to select).
4. Wait for the report to generate (can take 1–2 minutes for large files).
5. View the full YData Profiling report in the page.

## API Endpoints

| Method | Endpoint     | Description                          |
|--------|--------------|--------------------------------------|
| GET    | `/`          | API info                             |
| POST   | `/upload`    | Upload CSV, returns `report_id`      |
| GET    | `/report/{report_id}` | Serve generated report HTML |

## MongoDB

Uploaded CSV files are stored in MongoDB with:

- `report_id`, `filename`, `uploaded_at`, `row_count`, `column_count`, `columns`, `csv_content`, `file_size_bytes`

Large files (>14MB) store metadata only. Set `MONGODB_URI` to override the default in `config.py`.

## Tech Stack

- **Backend**: FastAPI, pandas, ydata-profiling, pymongo
- **Frontend**: HTML5, CSS3, vanilla JavaScript
