import os
import sys
import traceback

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# Simple app for Vercel
try:
    from server import app
    print("[VERCEL] App imported successfully")
except Exception as e:
    print(f"[VERCEL] Error importing server: {e}")
    # Print full traceback for debugging
    print(f"[VERCEL] Traceback: {traceback.format_exc()}")
    # Create a simple error page
    from flask import Flask
    app = Flask(__name__)

    @app.route('/')
    @app.route('/<path:path>')
    def error_page(path=''):
        error_title = f"Server Error: {e}"
        error_trace = traceback.format_exc()
        html = f"""
        <!DOCTYPE html>
        <html>
        <head><title>{error_title}</title></head>
        <body>
        <h1>Server Configuration Error</h1>
        <h2>{error_title}</h2>
        <details style="background: #f4f4f4; padding: 10px; margin: 10px 0;">
        <summary>Technical Details (click to expand)</summary>
        <pre>{error_trace}</pre>
        </details>
        <p><strong>Steps to fix</strong>:</p>
        <ol>
        <li>Check Vercel environment variables</li>
        <li>Verify server.py file has no syntax errors</li>
        <li>Check database connection parameters</li>
        <li>Set ENCRYPTION_KEY and SECRET_KEY if needed</li>
        </ol>
        <p>Visit the Vercel dashboard for deployment logs.</p>
        </body>
        </html>
        """
        return html, 500
    # End of try-except

# Health check endpoint
@app.route('/health')
def health_check():
    return '{"status": "ok", "timestamp": "2026-07-21"}', 200, {'Content-Type': 'application/json'}

# Now import app functions for login, etc.
# This approach ensures basic endpoint availability even if server.py imports fail

handler = app
