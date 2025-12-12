"""Main FastAPI application for DDoS Firewall."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from backend.middleware.ddos_protection import DDoSProtectionMiddleware
from backend.routers import monitoring, stats
from backend.database.connection import engine, Base
from backend.config import settings
import os

# Create database tables (with error handling)
if engine:
    try:
        Base.metadata.create_all(bind=engine)
        print("[OK] Database tables initialized successfully")
    except Exception as e:
        print(f"[WARNING] Could not connect to database: {e}")
        print("[WARNING] The application will continue, but database features may not work.")
        print("[WARNING] Please ensure MySQL is running and the database 'ddos_firewall' exists.")
else:
    print("[WARNING] Database engine not available. Please check your database configuration.")

# Initialize FastAPI app
app = FastAPI(
    title="DDoS Firewall",
    description="Real-time DDoS protection and monitoring system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add DDoS protection middleware (should be added before other middleware)
app.add_middleware(DDoSProtectionMiddleware)

# Include routers
app.include_router(monitoring.router)
app.include_router(stats.router)

# Serve static files (frontend)
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/static", StaticFiles(directory=frontend_path), name="static")


@app.get("/")
async def root():
    """Serve the main frontend page."""
    frontend_file = os.path.join(frontend_path, "index.html")
    if os.path.exists(frontend_file):
        return FileResponse(frontend_file)
    return {"message": "DDoS Firewall API", "status": "running"}


@app.get("/styles.css")
async def get_css():
    """Serve CSS file."""
    css_file = os.path.join(frontend_path, "styles.css")
    if os.path.exists(css_file):
        return FileResponse(css_file, media_type="text/css")
    return {"error": "CSS file not found"}


@app.get("/app.js")
async def get_js():
    """Serve JavaScript file."""
    js_file = os.path.join(frontend_path, "app.js")
    if os.path.exists(js_file):
        return FileResponse(js_file, media_type="application/javascript")
    return {"error": "JavaScript file not found"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "ddos_firewall"}

