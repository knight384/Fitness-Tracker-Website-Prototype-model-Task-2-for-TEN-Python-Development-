"""
AERO-FIT  ·  run.py
Flask application entry point.

Usage:
    python run.py                   # development server (debug on)
    flask --app run:app run         # explicit flask CLI

Production:
    gunicorn "run:app" -w 4 -b 0.0.0.0:8000
"""

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True,          # set False in production
    )
