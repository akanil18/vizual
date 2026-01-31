import os

# MongoDB connection URI - use MONGODB_URI env var to override
MONGODB_URI = os.getenv(
    "MONGODB_URI",
    "mongodb+srv://paliwalanil132_db_user:QadsIhl0LRvfXDIW@cluster0.s1legbu.mongodb.net/",
)
DATABASE_NAME = os.getenv("MONGODB_DATABASE", "datavisulize")
COLLECTION_NAME = os.getenv("MONGODB_COLLECTION", "csv_uploads")
