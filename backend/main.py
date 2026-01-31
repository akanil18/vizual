import tempfile
import uuid
from datetime import datetime
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
from ydata_profiling import ProfileReport

from config import COLLECTION_NAME, DATABASE_NAME, MONGODB_URI

app = FastAPI(title="Data Analysis Report API")

# MongoDB client (lazy init)
_db = None


def get_db():
    global _db
    if _db is None:
        client = MongoClient(MONGODB_URI)
        try:
            client.admin.command("ping")
        except ConnectionFailure:
            raise RuntimeError("Failed to connect to MongoDB")
        _db = client[DATABASE_NAME]
    return _db


@app.on_event("startup")
async def startup_event():
    """Verify MongoDB connection on startup."""
    get_db()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Data Analysis API - Upload CSV to get profiling report"}


# Store report paths (in production, use Redis or database)
report_cache: dict[str, Path] = {}


@app.post("/upload")
async def upload_csv(file: UploadFile = File(...)):
    """Upload CSV file and generate YData Profiling report. Returns report_id for fetching."""
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a CSV file")

    try:
        contents = await file.read()
        df = pd.read_csv(pd.io.common.BytesIO(contents))

        if df.empty:
            raise HTTPException(status_code=400, detail="The CSV file is empty")

        # Generate report with ydata-profiling
        profile = ProfileReport(
            df,
            title=f"Data Analysis Report - {file.filename}",
            minimal=False,
        )

        report_id = str(uuid.uuid4())
        temp_dir = Path(tempfile.gettempdir()) / "datavisulize_reports"
        temp_dir.mkdir(exist_ok=True)
        report_path = temp_dir / f"{report_id}.html"

        profile.to_file(str(report_path))
        report_cache[report_id] = report_path

        # Store in MongoDB (documents limited to 16MB)
        try:
            db = get_db()
            collection = db[COLLECTION_NAME]
            max_content_size = 14 * 1024 * 1024  # 14MB to stay under 16MB limit
            csv_content = contents.decode("utf-8", errors="replace") if len(contents) <= max_content_size else None
            doc = {
                "report_id": report_id,
                "filename": file.filename,
                "uploaded_at": datetime.utcnow(),
                "row_count": len(df),
                "column_count": len(df.columns),
                "columns": list(df.columns),
                "file_size_bytes": len(contents),
            }
            if csv_content is not None:
                doc["csv_content"] = csv_content
            else:
                doc["csv_content"] = "(file too large to store full content)"
            collection.insert_one(doc)
        except Exception as e:
            # Log but don't fail the request - report was still generated
            print(f"Warning: Failed to store in MongoDB: {e}")

        return {"report_id": report_id, "filename": file.filename}
    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="The CSV file appears to be empty")
    except pd.errors.ParserError as e:
        raise HTTPException(status_code=400, detail=f"Invalid CSV format: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@app.get("/report/{report_id}")
async def get_report(report_id: str):
    """Serve the generated report HTML."""
    if report_id not in report_cache:
        raise HTTPException(status_code=404, detail="Report not found or expired")

    report_path = report_cache[report_id]
    if not report_path.exists():
        del report_cache[report_id]
        raise HTTPException(status_code=404, detail="Report expired")

    return FileResponse(
        path=str(report_path),
        media_type="text/html",
    )
