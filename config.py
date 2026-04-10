import os

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'classified_output'
DB_FOLDER = 'central_db'

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(DB_FOLDER, exist_ok=True)