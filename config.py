import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads_private")


class Config:
    SECRET_KEY = os.environ.get("CROPVISION_SECRET_KEY", "cropvision-dev-secret-key-change-in-prod")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(INSTANCE_DIR, 'cropvision.db')}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session & Remember Me
    PERMANENT_SESSION_LIFETIME = timedelta(days=14)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # File uploads (private folder, served only after ownership check)
    UPLOAD_FOLDER = UPLOAD_DIR
    HEALTH_UPLOAD_FOLDER = os.path.join(UPLOAD_DIR, "crop_health")
    SOIL_UPLOAD_FOLDER = os.path.join(UPLOAD_DIR, "soil_reports")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB limit

    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
    ALLOWED_SOIL_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "txt"}

    # Weather cache file
    WEATHER_CACHE_FILE = os.path.join(INSTANCE_DIR, "weather_cache.json")
    WEATHER_CACHE_TTL_SECONDS = 1800  # 30 minutes live cache
