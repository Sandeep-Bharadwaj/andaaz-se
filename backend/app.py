"""FastAPI app (Milestone 3). It serves frontend/ and the three routes that page uses.

POST /upload-url   {"filename": "halwa.m4a"}
                   -> {"job_id", "upload_url"}: the page PUTs the file to upload_url (presigned S3)
POST /jobs         {"job_id", "languages": ["en-IN", "hi-IN"]}
                   -> {"job_id"}: starts processing the uploaded file
GET  /jobs/{id}    -> {"status": "transcribing" | "writing" | "clipping"}
                   -> {"status": "done", "recipe": Recipe, "clips": {"1": url, "2": url}}
                   -> {"status": "failed", "error": "a message the cook can act on"}
                   -> 404 if there is no such job

The page turns away recordings over 15 minutes, but a browser can't always read the length,
so this has to check it too.
"""
