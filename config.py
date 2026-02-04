"""
Configuration settings for the Stanbic Bank Uganda Online Banking System.
Contains database configuration, secret keys, mail settings, and face recognition config.
"""

import os
from datetime import timedelta

class Config:
    """Base configuration class with all app settings."""
    
    # Secret key for session management (change in production!)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'stanbic-bank-uganda-secret-key-2024'
    
    # Database configuration
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'stanbic.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Session configuration
    PERMANENT_SESSION_LIFETIME = timedelta(hours=2)
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Mail configuration for email verification
    MAIL_SERVER = os.environ.get('MAIL_SERVER') or 'smtp.gmail.com'
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER') or \
        ('Stanbic Bank Uganda', os.environ.get('MAIL_USERNAME') or 'noreply@stanbic.com')
    
    # Email settings
    MAIL_SUPPRESS_SEND = False
    MAIL_DEBUG = False
    
    # Development mode (shows verification codes on page instead of sending emails)
    DEVELOPMENT_MODE = os.environ.get('DEVELOPMENT_MODE', 'True').lower() == 'true'
    
    # Application settings
    BANK_NAME = 'Stanbic Bank Uganda'
    CURRENCY = 'UGX'
    CURRENCY_SYMBOL = 'UGX'
    
    # Face Recognition Settings (DeepFace)
    FACE_RECOGNITION_MODEL = os.environ.get('FACE_RECOGNITION_MODEL', 'VGG-Face')
    # Available models: VGG-Face, Facenet, Facenet512, OpenFace, DeepFace, DeepID, Dlib, ArcFace, SFace
    
    FACE_RECOGNITION_DISTANCE_METRIC = os.environ.get('FACE_RECOGNITION_DISTANCE_METRIC', 'cosine')
    # Available metrics: cosine, euclidean, euclidean_l2
    
    FACE_RECOGNITION_THRESHOLD = float(os.environ.get('FACE_RECOGNITION_THRESHOLD', '0.6'))
    # Threshold for face matching (0.4-0.6 recommended, lower = stricter)
    
    PRELOAD_FACE_MODELS = os.environ.get('PRELOAD_FACE_MODELS', 'False').lower() == 'true'
    # Preload models on startup for faster first use
    
    # Security questions (2 default admin questions)
    DEFAULT_SECURITY_QUESTIONS = [
        "What was the name of your first pet?",
        "In which city were you born?",
        "What is your mother's maiden name?",
        "What was the name of your first school?",
        "What is your favorite book?",
        "What is the name of your favorite teacher?",
        "What is your favorite color?",
        "In which city did you meet your spouse?"
    ]
    
    # Transaction limits
    DAILY_WITHDRAWAL_LIMIT = 5000000  # 5 million UGX
    DAILY_PAYMENT_LIMIT = 10000000    # 10 million UGX
    MIN_TRANSACTION_AMOUNT = 1000     # 1,000 UGX
    MAX_TRANSACTION_AMOUNT = 50000000  # 50 million UGX
    
    # Account settings
    MIN_ACCOUNT_BALANCE = 0
    INITIAL_DEPOSIT_REQUIRED = False
    
    # Pagination
    TRANSACTIONS_PER_PAGE = 20
    USERS_PER_PAGE = 50
    NOTIFICATIONS_PER_PAGE = 20
    
    # Security settings
    PASSWORD_MIN_LENGTH = 8
    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_DURATION = timedelta(minutes=30)
    
    # Verification code settings
    VERIFICATION_CODE_LENGTH = 6
    VERIFICATION_CODE_EXPIRY = timedelta(hours=24)
    
    # File upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    DEVELOPMENT_MODE = True
    MAIL_SUPPRESS_SEND = True
    

class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    DEVELOPMENT_MODE = False
    SESSION_COOKIE_SECURE = True
    MAIL_SUPPRESS_SEND = False
    
    # Override with environment variables in production
    SECRET_KEY = os.environ.get('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')


class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False
    MAIL_SUPPRESS_SEND = True


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}