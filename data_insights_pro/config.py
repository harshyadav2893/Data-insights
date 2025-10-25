import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-super-secret-key-change-in-production'
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max
    ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}
    
    # Analysis settings
    MAX_CHART_ROWS = 10000  # For performance
    CORRELATION_THRESHOLD = 0.5
    OUTLIER_THRESHOLD = 3  # Standard deviations
