from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
import os
import sqlite3
import hashlib
import jwt
import datetime
import logging
from functools import wraps
from dotenv import load_dotenv
from collections import deque, defaultdict
from config import config

# Load environment variables
load_dotenv()

def create_app(config_name=None):
    """Application factory pattern"""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Set up logging
    logging.basicConfig(
        level=getattr(logging, app.config['LOG_LEVEL']),
        format='%(asctime)s %(levelname)s %(name)s %(message)s'
    )
    
    # Enable CORS
    CORS(app)
    
    # Simple in-memory context store for conversation memory
    conversation_context = defaultdict(lambda: deque(maxlen=5))
    
    # Initialize OpenAI client
    api_key = app.config['OPENAI_API_KEY']
    client = None
    
    try:
        if api_key and api_key.startswith('sk-'):
            import httpx
            http_client = httpx.Client()
            client = OpenAI(api_key=api_key, http_client=http_client)
            logging.info("✅ OpenAI client initialized successfully!")
        else:
            logging.warning("No valid OpenAI API key found")
    except Exception as e:
        logging.error(f"Failed to initialize OpenAI client: {e}")
    
    # Database setup
    DATABASE = app.config.get('DATABASE_URL', 'chat_app.db')
    if DATABASE.startswith('sqlite:///'):
        DATABASE = DATABASE.replace('sqlite:///', '')
    elif DATABASE == 'sqlite:///:memory:':
        DATABASE = ':memory:'
    
    def init_db():
        """Initialize the database with users and sessions tables."""
        try:
            logging.info(f"Initializing database at: {DATABASE}")
            with sqlite3.connect(DATABASE) as conn:
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        email TEXT UNIQUE NOT NULL,
                        password_hash TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS sessions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        title TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (id)
                    )
                ''')
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id INTEGER NOT NULL,
                        user_id INTEGER NOT NULL,
                        question TEXT NOT NULL,
                        answer TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (session_id) REFERENCES sessions (id),
                        FOREIGN KEY (user_id) REFERENCES users (id)
                    )
                ''')
                conn.commit()
                logging.info("Database tables created successfully")
        except Exception as e:
            logging.error(f"Database initialization error: {e}")
            raise
    
    def hash_password(password):
        """Hash a password using SHA-256."""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def generate_token(user_id, username):
        """Generate JWT token for user."""
        logging.info(f"Creating token for user_id={user_id}, username={username}")
        
        payload = {
            'user_id': user_id,
            'username': username,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }
        
        token = jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')
        logging.info(f"Token created successfully")
        return token
    
    def verify_token(token):
        """Verify JWT token and return user info."""
        try:
            payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            logging.warning("Token has expired")
            return None
        except jwt.InvalidTokenError:
            logging.warning("Invalid token")
            return None
    
    def token_required(f):
        """Decorator to require valid JWT token."""
        @wraps(f)
        def decorated(*args, **kwargs):
            token = request.headers.get('Authorization')
            if not token:
                return jsonify({'error': 'Token is missing'}), 401
            
            if token.startswith('Bearer '):
                token = token[7:]
            
            user_info = verify_token(token)
            if not user_info:
                return jsonify({'error': 'Token is invalid or expired'}), 401
            
            return f(user_info, *args, **kwargs)
        return decorated
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        """Health check endpoint for Cloud Run"""
        try:
            # Test database connection
            with sqlite3.connect(DATABASE) as conn:
                conn.execute('SELECT 1').fetchone()
            
            # Test OpenAI client if available
            openai_status = "available" if client else "unavailable"
            
            return jsonify({
                'status': 'healthy',
                'timestamp': datetime.datetime.utcnow().isoformat(),
                'version': '1.0.0',
                'database': 'connected',
                'openai': openai_status
            }), 200
        except Exception as e:
            logging.error(f"Health check failed: {e}")
            return jsonify({
                'status': 'unhealthy',
                'timestamp': datetime.datetime.utcnow().isoformat(),
                'error': str(e)
            }), 500
    
    # Readiness probe
    @app.route('/ready')
    def readiness_check():
        """Readiness check endpoint"""
        return jsonify({'status': 'ready'}), 200
    
    # User registration
    @app.route('/api/register', methods=['POST'])
    def register():
        """Register a new user"""
        try:
            data = request.get_json()
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')
            
            if not all([username, email, password]):
                return jsonify({'error': 'Missing required fields'}), 400
            
            password_hash = hash_password(password)
            
            with sqlite3.connect(DATABASE) as conn:
                try:
                    conn.execute(
                        'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                        (username, email, password_hash)
                    )
                    conn.commit()
                    
                    user_id = conn.lastrowid
                    token = generate_token(user_id, username)
                    
                    logging.info(f"User registered successfully: {username}")
                    return jsonify({
                        'message': 'User registered successfully',
                        'token': token,
                        'user': {'id': user_id, 'username': username, 'email': email}
                    }), 201
                    
                except sqlite3.IntegrityError:
                    return jsonify({'error': 'Username or email already exists'}), 409
                    
        except Exception as e:
            logging.error(f"Registration error: {e}")
            return jsonify({'error': 'Internal server error'}), 500
    
    # User login
    @app.route('/api/login', methods=['POST'])
    def login():
        """Login user"""
        try:
            data = request.get_json()
            username = data.get('username')
            password = data.get('password')
            
            if not all([username, password]):
                return jsonify({'error': 'Missing username or password'}), 400
            
            password_hash = hash_password(password)
            
            with sqlite3.connect(DATABASE) as conn:
                user = conn.execute(
                    'SELECT id, username, email FROM users WHERE username = ? AND password_hash = ?',
                    (username, password_hash)
                ).fetchone()
                
                if user:
                    user_id, username, email = user
                    token = generate_token(user_id, username)
                    
                    logging.info(f"User logged in successfully: {username}")
                    return jsonify({
                        'message': 'Login successful',
                        'token': token,
                        'user': {'id': user_id, 'username': username, 'email': email}
                    }), 200
                else:
                    return jsonify({'error': 'Invalid credentials'}), 401
                    
        except Exception as e:
            logging.error(f"Login error: {e}")
            return jsonify({'error': 'Internal server error'}), 500
    
    # Chat endpoint
    @app.route('/api/chat', methods=['POST'])
    @token_required
    def chat(user_info):
        """Handle chat requests"""
        try:
            if not client:
                return jsonify({'error': 'OpenAI service unavailable'}), 503
            
            data = request.get_json()
            message = data.get('message', '').strip()
            session_id = data.get('session_id')
            
            if not message:
                return jsonify({'error': 'Message cannot be empty'}), 400
            
            user_id = user_info['user_id']
            
            # Get conversation context
            context_key = f"{user_id}_{session_id}" if session_id else str(user_id)
            context = conversation_context[context_key]
            
            # Build context for the AI
            context_messages = []
            for q, a in context:
                context_messages.extend([
                    {"role": "user", "content": q},
                    {"role": "assistant", "content": a}
                ])
            
            # Add current message
            context_messages.append({"role": "user", "content": message})
            
            # Get AI response
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant."}
                ] + context_messages,
                max_tokens=500,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content
            
            # Store in context
            context.append((message, ai_response))
            
            # Store in database if session_id provided
            if session_id:
                with sqlite3.connect(DATABASE) as conn:
                    conn.execute(
                        'INSERT INTO messages (session_id, user_id, question, answer) VALUES (?, ?, ?, ?)',
                        (session_id, user_id, message, ai_response)
                    )
                    conn.commit()
            
            logging.info(f"Chat response generated for user {user_id}")
            return jsonify({
                'response': ai_response,
                'session_id': session_id
            }), 200
            
        except Exception as e:
            logging.error(f"Chat error: {e}")
            return jsonify({'error': 'Failed to generate response'}), 500
    
    # Initialize database on startup
    with app.app_context():
        try:
            init_db()
            logging.info("Database initialized")
        except Exception as e:
            logging.error(f"Database initialization failed: {e}")
            # Try to initialize again
            init_db()
            logging.info("Database initialized on retry")
    
    return app

# Create app instance
app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
