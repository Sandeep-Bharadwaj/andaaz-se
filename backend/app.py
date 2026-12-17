"""FastAPI app (Milestone 3).

POST /upload-url   presigned S3 URL for a recording
POST /jobs         start processing an uploaded recording
GET  /jobs/{id}    status, then the recipe with playable clip URLs
"""
