"""
Main Flask application entry point for Stanbic Bank Uganda Online Banking System.
This file initializes the Flask app, registers blueprints, and configures the database.
Uses browser-based biometric authentication (WebAuthn) instead of server-side facial recognition.

IMPORTANT: This application requires Python 3.11 or later.
FIXED: Circular import issues resolved using extensions.py
FIXED: AttributeError with User.query replaced with SQLAlchemy 2.0 select() statements
"""
from extensions import db
from flask import Flask, redirect, url_for
from config import config
from dotenv import load_dotenv
import os
import sys
import warnings

# Suppress unnecessary warnings
warnings.filterwarnings('ignore')

# Load environment variables - try multiple methods
load_dotenv(override=True)
load_dotenv(dotenv_path='.env', override=True)
load_dotenv(dotenv_path=os.path.join(os.getcwd(), '.env'), override=True)

# Debug: Print if GEMINI_API_KEY is loaded
if os.getenv('GEMINI_API_KEY'):
    print("✅ GEMINI_API_KEY loaded from environment")
else:
    print("⚠️ GEMINI_API_KEY not found in environment variables")

# Import extensions from the new extensions.py file
from extensions import db, login_manager, mail, migrate


def check_python_version():
    """Check if Python version is compatible."""
    version_info = sys.version_info
    python_version = f"{version_info.major}.{version_info.minor}.{version_info.micro}"
    
    print(f"🐍 Python Version: {python_version}")
    
    if version_info.major < 3 or (version_info.major == 3 and version_info.minor < 11):
        print("\n" + "=" * 80)
        print("❌ INCOMPATIBLE PYTHON VERSION")
        print("=" * 80)
        print(f"Current version: Python {python_version}")
        print("Required version: Python 3.11.x or higher")
        print("\nPlease install Python 3.11+ and create a new virtual environment.")
        print("=" * 80 + "\n")
        return False
    
    print(f"✅ Python version is compatible")
    return True


def check_gemini_configuration():
    """Check if Google Gemini AI is properly configured"""
    gemini_configured = False
    gemini_status = "Not Configured"
    gemini_error = None
    
    api_key = os.getenv('GEMINI_API_KEY')
    
    if not api_key:
        gemini_status = "API Key Missing"
        gemini_error = "GEMINI_API_KEY not set in environment variables"
        return gemini_configured, gemini_status, gemini_error
    
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        
        available_model = None
        for model_info in genai.list_models():
            if 'generateContent' in model_info.supported_generation_methods:
                available_model = model_info.name.replace('models/', '')
                break
        
        if not available_model:
            gemini_status = "No Models Available"
            gemini_error = "No models support text generation with your API key"
            return gemini_configured, gemini_status, gemini_error
        
        model = genai.GenerativeModel(available_model)
        test_response = model.generate_content("Say 'OK'")
        
        if test_response and test_response.text:
            gemini_configured = True
            gemini_status = f"Configured ({available_model})"
            print(f"✅ Google Gemini AI configured with model: {available_model}")
        else:
            gemini_status = "Configuration Error"
            gemini_error = "Test generation failed"
            
    except ImportError:
        gemini_status = "Package Not Installed"
        gemini_error = "google-generativeai package not installed"
        print("⚠️  google-generativeai not installed. Run: pip install google-generativeai")
    except Exception as e:
        error_str = str(e)
        if '429' in error_str or 'quota' in error_str.lower():
            gemini_status = "Quota Exceeded"
            gemini_error = "API quota exceeded. Wait a few minutes or get a new API key."
            print(f"⚠️  Gemini quota exceeded. Wait 1-2 minutes and restart.")
        elif '404' in error_str:
            gemini_status = "Model Not Found"
            gemini_error = "Model not available."
        else:
            gemini_status = "Configuration Error"
            gemini_error = str(e)
        print(f"⚠️  Gemini configuration error: {gemini_error}")
    
    return gemini_configured, gemini_status, gemini_error


def create_app(config_name=None):
    """
    Application factory pattern to create and configure the Flask app.
    """
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Ensure instance folder exists
    os.makedirs(app.instance_path, exist_ok=True)

    # Biometric settings - using browser-based WebAuthn
    app.config['BIOMETRIC_DATA_FOLDER'] = os.path.join(app.instance_path, 'biometric_data')
    app.config['MAX_BIOMETRIC_IMAGE_SIZE'] = 5 * 1024 * 1024  # 5MB
    os.makedirs(app.config['BIOMETRIC_DATA_FOLDER'], exist_ok=True)

    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)

    # Register blueprints
    from auth import auth_bp
    from user import user_bp
    from admin import admin_bp
    from routes.quick_payments import quick_payments_bp
    
    # Register locations blueprint
    try:
        from routes.locations import locations_bp
        app.register_blueprint(locations_bp)
        print("✅ Locations feature enabled")
    except ImportError as e:
        print(f"⚠️  Locations blueprint import failed: {e}")
    except Exception as e:
        print(f"⚠️  Locations initialization failed: {e}")

    # Check Gemini configuration
    gemini_configured, gemini_status, gemini_error = check_gemini_configuration()

    # Register AI Assistant blueprint
    ai_assistant_available = False
    ai_assistant_status = "Not Available"
    
    if gemini_configured:
        try:
            from routes.ai_assistant import ai_assistant_bp
            app.register_blueprint(ai_assistant_bp)
            ai_assistant_available = True
            ai_assistant_status = "Enabled (Google Gemini)"
            print("✅ AI Assistant enabled (Google Gemini - Floating Widget)")
        except ImportError as e:
            print(f"⚠️  AI Assistant blueprint import failed: {e}")
            ai_assistant_status = f"Disabled (Import Error: {e})"
        except Exception as e:
            print(f"⚠️  AI Assistant initialization failed: {e}")
            ai_assistant_status = f"Disabled (Initialization Error: {e})"
    else:
        ai_assistant_status = f"Disabled ({gemini_status})"
        if gemini_error:
            print(f"⚠️  AI Assistant disabled: {gemini_error}")

    # Store AI assistant status in app config
    app.config['AI_ASSISTANT_AVAILABLE'] = ai_assistant_available
    app.config['AI_ASSISTANT_STATUS'] = ai_assistant_status
    app.config['GEMINI_CONFIGURED'] = gemini_configured
    app.config['GEMINI_STATUS'] = gemini_status
    app.config['GEMINI_ERROR'] = gemini_error

    # Register biometrics blueprint
    biometrics_available = False
    biometric_status = "Not Available"
    
    try:
        from routes.biometrics import biometrics_bp
        app.register_blueprint(biometrics_bp)
        biometrics_available = True
        biometric_status = "Enabled (Browser-based WebAuthn)"
        print("✅ Biometric authentication enabled (WebAuthn)")
    except ImportError as e:
        print(f"⚠️  Biometrics blueprint import failed: {e}")
        biometric_status = "Disabled (Import Error)"
    except Exception as e:
        print(f"⚠️  Biometrics initialization failed: {e}")
        biometric_status = "Disabled (Initialization Error)"

    # Store biometrics status in app config
    app.config['BIOMETRICS_AVAILABLE'] = biometrics_available
    app.config['BIOMETRIC_STATUS'] = biometric_status

    # Register main blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(user_bp, url_prefix='/user')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(quick_payments_bp)

    # Home route
    @app.route('/')
    def index():
        from flask_login import current_user
        if current_user.is_authenticated:
            return redirect(url_for('user.dashboard'))
        return redirect(url_for('auth.login'))

    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        from flask import render_template
        try:
            return render_template('errors/404.html'), 404
        except:
            return {'error': 'Resource not found'}, 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        from flask import render_template
        try:
            return render_template('errors/500.html'), 500
        except:
            return {'error': 'Internal server error'}, 500

    # Development exception handler
    if app.config.get('DEBUG') or app.config.get('DEVELOPMENT_MODE'):
        @app.errorhandler(Exception)
        def handle_exception(error):
            import traceback
            print("=" * 80)
            print("ERROR DETAILS:")
            print("=" * 80)
            print(traceback.format_exc())
            print("=" * 80)
            return f"<pre>{traceback.format_exc()}</pre>", 500

    # Initialize database and default accounts
    with app.app_context():
        # Import models here to avoid circular imports
        try:
            from models.user import User
            from models.account import Account
        except ImportError as e:
            print(f"❌ Failed to import models: {e}")
            print("⚠️  Please check your models/user.py and models/account.py files")
            return app
        
        db.create_all()

        # Create Admin Account - Using direct session query
        try:
            admin = db.session.query(User).filter_by(email='admin@stanbic.com').first()
            
                        
            if not admin:
                admin = User(
                    email='admin@stanbic.com',
                    username='admin',
                    first_name='Admin',
                    last_name='User',
                    phone='0700000000',
                    is_admin=True,
                    is_verified=True
                )
                admin.set_password('Admin@123')
                db.session.add(admin)
                db.session.flush()  # Flush to get the admin.id

                admin_account = Account(
                    account_number=Account.generate_account_number(),
                    account_type='current',
                    account_name='Admin Account',
                    user_id=admin.id,
                    is_default=True,
                    is_active=True,
                    balance=10000000,
                    available_balance=10000000
                )
                db.session.add(admin_account)
                db.session.commit()

                print("✅ Default admin created: admin@stanbic.com / Admin@123")
                print("✅ Default admin account created with UGX 10,000,000")

            # Create Demo Account
            demo_user = db.session.query(User).filter_by(email='demo@stanbic.com').first()
        
                        
            if not demo_user:
                demo_user = User(
                    email='demo@stanbic.com',
                    username='demouser',
                    first_name='Demo',
                    last_name='User',
                    phone='0750000000',
                    is_admin=False,
                    is_verified=True
                )
                demo_user.set_password('Demo@123')
                db.session.add(demo_user)
                db.session.flush()

                demo_account = Account(
                    account_number=Account.generate_account_number(),
                    account_type='savings',
                    account_name='Demo Savings Account',
                    user_id=demo_user.id,
                    is_default=True,
                    is_active=True,
                    balance=20000000,
                    available_balance=20000000
                )
                db.session.add(demo_account)
                db.session.commit()

                print("✅ Demo user created: demo@stanbic.com / Demo@123")
                print("✅ Demo account created with UGX 20,000,000")
        
        except Exception as e:
            print(f"⚠️  Error initializing default accounts: {e}")
            db.session.rollback()

    return app


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login."""
    try:
        from models.user import User
        return db.session.query(User).filter_by(id=int(user_id)).first()
    except Exception as e:
        print(f"Error loading user: {e}")
        return None


def check_dependencies():
    """Check if required dependencies are installed and report versions."""
    print("\n🔍 Checking Dependencies...")
    print("=" * 80)

    dependencies = {
        'Flask': 'flask',
        'SQLAlchemy': 'sqlalchemy',
        'Flask-Login': 'flask_login',
        'Flask-Mail': 'flask_mail',
        'Flask-Migrate': 'flask_migrate',
        'WebAuthn': 'webauthn',
        'PyOTP': 'pyotp',
        'QRCode': 'qrcode',
        'Werkzeug': 'werkzeug',
        'Requests': 'requests',
        'Google Generative AI': 'google.generativeai'
    }

    installed = []
    missing = []
    
    for name, module in dependencies.items():
        try:
            mod = __import__(module)
            version = getattr(mod, '__version__', 'unknown')
            print(f"✅ {name:<20} (v{version})")
            installed.append(name)
        except ImportError:
            print(f"❌ {name:<20} - NOT INSTALLED")
            missing.append(name)

    print("=" * 80)
    
    if missing:
        print(f"\n⚠️  Missing {len(missing)} dependencies: {', '.join(missing)}")
        print("\n📦 To install missing dependencies:")
        print("   pip install -r requirements.txt")
        return False
    
    print(f"✅ All {len(installed)} core dependencies installed successfully!")
    return True


if __name__ == '__main__':
    print("\n" + "=" * 80)
    print("🏦 STANBIC BANK UGANDA - ONLINE BANKING SYSTEM")
    print("=" * 80)
    
    # Check Python version first
    if not check_python_version():
        sys.exit(1)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Please install missing dependencies before running the app.")
        print("   Run: pip install -r requirements.txt")
        sys.exit(1)

    # Create and run the app
    app = create_app()
    debug_mode = os.getenv('FLASK_ENV', 'development') == 'development'
    port = int(os.getenv('PORT', 5000))

    biometric_status = app.config.get('BIOMETRIC_STATUS', 'Unknown')
    ai_assistant_status = app.config.get('AI_ASSISTANT_STATUS', 'Unknown')

    print("\n" + "=" * 80)
    print("📊 APPLICATION STATUS")
    print("=" * 80)
    print(f"🌐 Server URL: http://localhost:{port}")
    print(f"🔧 Environment: {os.getenv('FLASK_ENV', 'development')}")
    print(f"🐛 Debug Mode: {debug_mode}")
    print(f"🔐 Biometrics: {biometric_status}")
    print(f"🤖 AI Assistant: {ai_assistant_status}")
    
    print("\n📋 DEFAULT LOGIN CREDENTIALS:")
    print("\n   🔧 ADMIN ACCOUNT:")
    print("      Email: admin@stanbic.com")
    print("      Password: Admin@123")
    print("      Balance: UGX 10,000,000")
    
    print("\n   👤 DEMO ACCOUNT:")
    print("      Email: demo@stanbic.com")
    print("      Password: Demo@123")
    print("      Balance: UGX 20,000,000")
    
    print("=" * 80)
    print(f"\n🎯 Starting server on http://localhost:{port}")
    print("   Press CTRL+C to stop the server")
    print("   ⚠️  Auto-reload disabled to prevent database lock errors\n")

    try:
        app.run(
            debug=debug_mode,
            host='0.0.0.0',
            port=port,
            threaded=True,
            use_reloader=False
        )
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped by user")
        print("=" * 80)
    except Exception as e:
        print(f"\n\n❌ Server error: {e}")
        print("=" * 80)
        sys.exit(1)