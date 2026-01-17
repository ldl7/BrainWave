from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from openai import OpenAI
import os
import sys
import sqlite3
import hashlib
import jwt
import datetime
import json
import secrets
import string
import logging
import bcrypt
from functools import wraps
from dotenv import load_dotenv
from collections import deque, defaultdict

# Load environment variables from .env file
load_dotenv()

# Configure logging (replaces print statements)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Security: SECRET_KEY validation
SECRET_KEY = os.getenv('SECRET_KEY')
if not SECRET_KEY:
    if os.getenv('FLASK_ENV') == 'production':
        logger.critical('FATAL: SECRET_KEY environment variable is required in production')
        sys.exit(1)
    else:
        SECRET_KEY = 'dev-secret-key-change-in-production'
        logger.warning('Using default SECRET_KEY - DO NOT USE IN PRODUCTION')

if SECRET_KEY == 'dev-secret-key-change-in-production' and os.getenv('FLASK_ENV') == 'production':
    logger.critical('FATAL: Default SECRET_KEY detected in production environment')
    sys.exit(1)

app.config['SECRET_KEY'] = SECRET_KEY

# CORS Configuration - Restrict to allowed origins
ALLOWED_ORIGINS = os.getenv('ALLOWED_ORIGINS', 'http://localhost:3000,http://127.0.0.1:3000').split(',')
CORS(app, origins=ALLOWED_ORIGINS, supports_credentials=True)

# Rate Limiting Configuration
limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=['200 per day', '50 per hour'],
    storage_uri='memory://'
)

# Input validation constants
MAX_QUESTION_LENGTH = 2000
MAX_USERNAME_LENGTH = 50
MAX_EMAIL_LENGTH = 255
MAX_PASSWORD_LENGTH = 128
MIN_PASSWORD_LENGTH = 8

# Simple in-memory context store for conversation memory (temporary solution)
# Stores last 5 message pairs per session to provide context for follow-up questions
conversation_context = defaultdict(lambda: deque(maxlen=5))

# Initialize OpenAI client (no sensitive data in logs)
api_key = os.getenv('OPENAI_API_KEY')
try:
    if api_key and api_key.startswith('sk-'):
        import httpx
        http_client = httpx.Client()
        client = OpenAI(api_key=api_key, http_client=http_client)
        logger.info('OpenAI client initialized successfully')
    else:
        logger.warning('No valid OpenAI API key found')
        client = None
except Exception as e:
    logger.warning(f'Failed to initialize OpenAI client: {type(e).__name__}')
    client = None

# Database setup
DATABASE = os.getenv('DATABASE', 'chat_app.db')

def init_db():
    """Initialize the database with users and sessions tables."""
    with sqlite3.connect(DATABASE) as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                user_type TEXT DEFAULT 'student',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Migration: Add user_type column if it doesn't exist (for existing databases)
        try:
            conn.execute("ALTER TABLE users ADD COLUMN user_type TEXT DEFAULT 'student'")
            conn.commit()
        except sqlite3.OperationalError:
            pass  # Column already exists
            
        # Migration: Add image_data column to messages table
        try:
            conn.execute("ALTER TABLE messages ADD COLUMN image_data TEXT")
            conn.commit()
        except sqlite3.OperationalError:
            pass  # Column already exists
        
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
                subject TEXT DEFAULT 'general',
                is_welcome BOOLEAN DEFAULT 0,
                message_type TEXT DEFAULT 'response',
                hint_count INTEGER DEFAULT 0,
                parent_message_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (session_id) REFERENCES sessions (id),
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (parent_message_id) REFERENCES messages (id)
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS question_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                question TEXT NOT NULL,
                answer TEXT,
                is_correct BOOLEAN DEFAULT 0,
                attempt_number INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                FOREIGN KEY (session_id) REFERENCES sessions (id)
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS student_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE,
                math_total INTEGER DEFAULT 0,
                math_correct INTEGER DEFAULT 0,
                reading_total INTEGER DEFAULT 0,
                reading_correct INTEGER DEFAULT 0,
                grammar_total INTEGER DEFAULT 0,
                grammar_correct INTEGER DEFAULT 0,
                total_sessions INTEGER DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS parent_student_links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                parent_id INTEGER NOT NULL,
                student_id INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (parent_id) REFERENCES users (id),
                FOREIGN KEY (student_id) REFERENCES users (id),
                UNIQUE(parent_id, student_id)
            )
        ''')
        conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_question_attempts_user ON question_attempts(user_id)
        ''')
        conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_question_attempts_subject ON question_attempts(subject)
        ''')
        # New tables for SAT testing and student codes
        conn.execute('''
            CREATE TABLE IF NOT EXISTS student_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE,
                code TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS sat_test_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                question_id TEXT NOT NULL,
                category TEXT NOT NULL,
                question_text TEXT NOT NULL,
                selected_answer TEXT NOT NULL,
                correct_answer TEXT NOT NULL,
                is_correct BOOLEAN DEFAULT 0,
                explanation TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS subject_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                category TEXT NOT NULL,
                total_attempted INTEGER DEFAULT 0,
                total_correct INTEGER DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id),
                UNIQUE(user_id, category)
            )
        ''')
        conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_sat_attempts_user ON sat_test_attempts(user_id)
        ''')
        conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_sat_attempts_category ON sat_test_attempts(category)
        ''')
        
        # COPPA Compliance: Audit logging table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                target_type TEXT,
                target_id INTEGER,
                ip_address TEXT,
                user_agent TEXT,
                details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_audit_logs_user ON audit_logs(user_id)
        ''')
        conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_audit_logs_action ON audit_logs(action)
        ''')
        
        # COPPA Compliance: Parental consent tracking migrations
        try:
            conn.execute("ALTER TABLE users ADD COLUMN parent_id INTEGER REFERENCES users(id)")
            conn.commit()
        except sqlite3.OperationalError:
            pass  # Column already exists
        
        try:
            conn.execute("ALTER TABLE users ADD COLUMN parent_consent_date TIMESTAMP")
            conn.commit()
        except sqlite3.OperationalError:
            pass  # Column already exists
        
        try:
            conn.execute("ALTER TABLE users ADD COLUMN parent_consent_method TEXT")
            conn.commit()
        except sqlite3.OperationalError:
            pass  # Column already exists
            
        try:
            conn.execute("ALTER TABLE users ADD COLUMN grade_level INTEGER")
            conn.commit()
        except sqlite3.OperationalError:
            pass  # Column already exists
            
        try:
            conn.execute("ALTER TABLE users ADD COLUMN date_of_birth DATE")
            conn.commit()
        except sqlite3.OperationalError:
            pass  # Column already exists
            
        try:
            conn.execute("ALTER TABLE users ADD COLUMN privacy_policy_accepted TIMESTAMP")
            conn.commit()
        except sqlite3.OperationalError:
            pass  # Column already exists
        
        conn.commit()

def hash_password(password):
    """Hash a password using bcrypt (secure, salted, with cost factor)."""
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password_bytes, salt).decode('utf-8')

def verify_password(password, password_hash):
    """Verify a password against its bcrypt hash. Also handles legacy SHA-256 hashes."""
    password_bytes = password.encode('utf-8')
    
    # Check if it's a bcrypt hash (starts with $2b$ or $2a$)
    if password_hash.startswith('$2'):
        try:
            return bcrypt.checkpw(password_bytes, password_hash.encode('utf-8'))
        except Exception:
            return False
    else:
        # Legacy SHA-256 hash - verify and flag for migration
        legacy_hash = hashlib.sha256(password_bytes).hexdigest()
        return legacy_hash == password_hash

def needs_password_rehash(password_hash):
    """Check if password hash needs to be upgraded to bcrypt."""
    return not password_hash.startswith('$2')

def generate_token(user_id, username, user_type='student'):
    """Generate JWT token for user with reduced lifetime for security."""
    payload = {
        'user_id': user_id,
        'username': username,
        'user_type': user_type,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=4)  # Reduced from 24h to 4h
    }
    token = jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')
    logger.info(f'Token generated for user_id={user_id}')
    return token

def verify_token(token):
    """Verify JWT token and return user info."""
    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        logger.debug('Token expired')
        return None
    except jwt.InvalidTokenError:
        logger.debug('Invalid token')
        return None
    except Exception as e:
        logger.warning(f'Token verification error: {type(e).__name__}')
        return None

def require_auth(f):
    """Decorator to require authentication."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({"error": "Authentication required"}), 401
        
        token = auth_header.split(' ')[1]
        user_info = verify_token(token)
        
        if not user_info:
            return jsonify({"error": "Invalid or expired token"}), 401
        
        # Add user info to request context
        request.user_id = user_info['user_id']
        request.username = user_info['username']
        request.user_type = user_info.get('user_type', 'student')
        
        return f(*args, **kwargs)
    return decorated_function

def log_audit_event(user_id, action, target_type=None, target_id=None, details=None):
    """
    COPPA/FERPA Compliance: Log all data access and modifications.
    
    Actions to log:
    - LOGIN, LOGOUT, REGISTER
    - VIEW_PROGRESS, VIEW_CHILD_PROGRESS
    - ACCESS_CHAT_HISTORY, SEND_MESSAGE
    - LINK_STUDENT, UNLINK_STUDENT
    - DELETE_DATA, EXPORT_DATA
    """
    try:
        ip_address = request.remote_addr if request else None
        user_agent = request.headers.get('User-Agent', '')[:500] if request else None
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """INSERT INTO audit_logs 
                   (user_id, action, target_type, target_id, ip_address, user_agent, details)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (user_id, action, target_type, target_id, ip_address, user_agent, 
                 json.dumps(details) if details else None)
            )
            conn.commit()
    except Exception as e:
        logger.warning(f'Audit log failed: {type(e).__name__}')

# Initialize database on startup
init_db()

@app.route('/auth/register', methods=['POST'])
@limiter.limit("3 per hour")
def register():
    """Register a new user."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        user_type = data.get('user_type', 'student')
        if user_type not in ['student', 'parent']:
            user_type = 'student'
        
        if not all([username, email, password]):
            return jsonify({"error": "Username, email, and password are required"}), 400
        
        # Basic validation
        if len(username) < 3:
            return jsonify({"error": "Username must be at least 3 characters"}), 400
        
        if len(password) < 8:
            return jsonify({"error": "Password must be at least 8 characters"}), 400
        
        if '@' not in email:
            return jsonify({"error": "Invalid email format"}), 400
        
        # Hash password
        password_hash = hash_password(password)
        
        # Insert user into database
        try:
            with sqlite3.connect(DATABASE) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO users (username, email, password_hash, user_type) VALUES (?, ?, ?, ?)",
                    (username, email, password_hash, user_type)
                )
                user_id = cursor.lastrowid
                conn.commit()
                
                # Generate token
                token = generate_token(user_id, username)
                
                return jsonify({
                    "message": "User registered successfully",
                    "user_id": user_id,
                    "user_type": user_type,
                    "token": token
                }), 201
                
        except sqlite3.IntegrityError as e:
            if 'username' in str(e):
                return jsonify({"error": "Username already exists"}), 409
            elif 'email' in str(e):
                return jsonify({"error": "Email already exists"}), 409
            else:
                return jsonify({"error": "User already exists"}), 409
                
    except Exception as e:
        return jsonify({"error": f"Registration failed: {str(e)}"}), 500

@app.route('/auth/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():
    """Login user with bcrypt password verification."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        
        if not password or not (username or email):
            return jsonify({"error": "Username/email and password are required"}), 400
        
        # Fetch user with password hash for verification
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            if username:
                cursor.execute(
                    "SELECT id, username, user_type, password_hash FROM users WHERE username = ?",
                    (username,)
                )
            else:
                cursor.execute(
                    "SELECT id, username, user_type, password_hash FROM users WHERE email = ?",
                    (email,)
                )
            user = cursor.fetchone()
            
            if user and verify_password(password, user[3]):
                user_id, username, user_type, stored_hash = user
                user_type = user_type or 'student'
                
                # Upgrade legacy SHA-256 hash to bcrypt on successful login
                if needs_password_rehash(stored_hash):
                    new_hash = hash_password(password)
                    cursor.execute(
                        "UPDATE users SET password_hash = ? WHERE id = ?",
                        (new_hash, user_id)
                    )
                    conn.commit()
                    logger.info(f'Password hash upgraded for user_id={user_id}')
                
                token = generate_token(user_id, username, user_type)
                
                # Check if parent has linked students
                has_students = False
                if user_type == 'parent':
                    cursor.execute(
                        "SELECT COUNT(*) FROM parent_student_links WHERE parent_id = ?",
                        (user_id,)
                    )
                    has_students = cursor.fetchone()[0] > 0
                
                return jsonify({
                    "message": "Login successful",
                    "user_id": user_id,
                    "user_type": user_type,
                    "has_students": has_students,
                    "access_token": token
                }), 200
            else:
                return jsonify({"error": "Invalid credentials"}), 401
                
    except Exception as e:
        logger.error(f'Login error: {type(e).__name__}')
        return jsonify({"error": "Login failed"}), 500

@app.route('/chat/sessions', methods=['POST'])
@require_auth
def create_session():
    """Create a new chat session."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        title = data.get('title', 'New Chat Session')
        user_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Insert session
            cursor.execute(
                "INSERT INTO sessions (user_id, title) VALUES (?, ?)",
                (user_id, title)
            )
            session_id = cursor.lastrowid
            
            # Create welcome message for new session
            welcome_content = "Welcome to Brain Wave! 🧠✨ What are we studying today? I'm here to help you learn and understand concepts deeply. Feel free to ask me anything!"
            
            cursor.execute(
                "INSERT INTO messages (session_id, user_id, question, answer, is_welcome, message_type) VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, user_id, "", welcome_content, True, "welcome")
            )
            
            conn.commit()
            
            return jsonify({
                "message": "Session created successfully",
                "session_id": session_id,
                "title": title
            }), 201
            
    except Exception as e:
        logger.error(f'Session creation failed: {type(e).__name__}')
        return jsonify({"error": "Failed to create session"}), 500

@app.route('/chat/sessions', methods=['GET'])
@require_auth
def get_sessions():
    """Get user's chat sessions."""
    try:
        user_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, title, created_at FROM sessions WHERE user_id = ? ORDER BY created_at DESC",
                (user_id,)
            )
            sessions = cursor.fetchall()
            
            session_list = []
            for session in sessions:
                session_list.append({
                    "session_id": session[0],
                    "title": session[1],
                    "created_at": session[2]
                })
            
            return jsonify({"sessions": session_list}), 200
            
    except Exception as e:
        return jsonify({"error": f"Failed to get sessions: {str(e)}"}), 500

@app.route('/chat/sessions/<int:session_id>', methods=['GET'])
@require_auth
def get_session(session_id):
    """Get a specific chat session."""
    try:
        user_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id, title, created_at FROM sessions WHERE id = ? AND user_id = ?",
                (session_id, user_id)
            )
            session = cursor.fetchone()
            
            if not session:
                return jsonify({"error": "Session not found or access denied"}), 403
            
            return jsonify({
                "session_id": session[0],
                "title": session[1],
                "created_at": session[2]
            }), 200
            
    except Exception as e:
        return jsonify({"error": f"Failed to get session: {str(e)}"}), 500

@app.route('/chat/sessions/<int:session_id>', methods=['DELETE'])
@require_auth
def delete_session(session_id):
    """Delete a chat session."""
    try:
        user_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Verify session belongs to user
            cursor.execute(
                "SELECT id FROM sessions WHERE id = ? AND user_id = ?",
                (session_id, user_id)
            )
            if not cursor.fetchone():
                return jsonify({"error": "Session not found or access denied"}), 404
            
            # Delete messages first
            cursor.execute(
                "DELETE FROM messages WHERE session_id = ?",
                (session_id,)
            )
            
            # Delete question attempts linked to session
            cursor.execute(
                "DELETE FROM question_attempts WHERE session_id = ?",
                (session_id,)
            )

            # Delete session
            cursor.execute(
                "DELETE FROM sessions WHERE id = ?",
                (session_id,)
            )
            
            conn.commit()
            
            return jsonify({"message": "Session deleted successfully"}), 200
            
    except Exception as e:
        return jsonify({"error": f"Failed to delete session: {str(e)}"}), 500

@app.route('/chat/sessions/<int:session_id>/messages', methods=['GET'])
@require_auth
def get_session_messages(session_id):
    """Get messages for a specific chat session."""
    try:
        user_id = request.user_id
        
        # First verify the session belongs to the user
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id FROM sessions WHERE id = ? AND user_id = ?",
                (session_id, user_id)
            )
            session = cursor.fetchone()
            
            if not session:
                return jsonify({"error": "Session not found or access denied"}), 403
            
            # Get messages for the session
            cursor.execute(
                "SELECT id, question, answer, created_at, is_welcome, message_type, hint_count, parent_message_id, image_data FROM messages WHERE session_id = ? ORDER BY created_at ASC",
                (session_id,)
            )
            messages = cursor.fetchall()
            
            message_list = []
            for message in messages:
                msg_id, question, answer, created_at, is_welcome, message_type, hint_count, parent_message_id, image_data = message
                # Convert database format to frontend format
                # If question is not empty, it's a user message
                if question:
                    # Clean up legacy image marker if present
                    clean_question = question.replace(" [Image Uploaded]", "").strip()
                    msg_obj = {
                        "role": "user",
                        "content": clean_question,
                        "created_at": created_at,
                        "message_id": msg_id,
                        "message_type": "question"
                    }
                    if image_data:
                        msg_obj["image"] = image_data
                    message_list.append(msg_obj)
                # If answer is not empty, it's an AI message
                if answer:
                    message_list.append({
                        "role": "ai",
                        "content": answer,
                        "created_at": created_at,
                        "message_id": msg_id,
                        "message_type": message_type or "response",
                        "is_welcome": bool(is_welcome),
                        "hint_count": hint_count or 0,
                        "parent_message_id": parent_message_id
                    })
            
            return jsonify({"messages": message_list}), 200
            
    except Exception as e:
        return jsonify({"error": f"Failed to get messages: {str(e)}"}), 500
@app.route('/tutor/ask', methods=['POST'])
@require_auth
@limiter.limit("60 per minute")
def tutor_ask():
    """Endpoint that uses OpenAI to answer questions. Requires authentication."""
    logger.info(f'tutor_ask called, client status: {"initialized" if client else "None"}')
    try:
        data = request.get_json()
        if not data:
            return jsonify({
                "error": "No data provided",
                "status": "error"
            }), 400

        question = data.get('question', '')
        image_data = data.get('image')
        
        # Input validation - enforce length limits
        if question and len(question) > MAX_QUESTION_LENGTH:
            return jsonify({
                "error": f"Question exceeds maximum length of {MAX_QUESTION_LENGTH} characters",
                "status": "error"
            }), 400
        
        if not question and not image_data:
             return jsonify({
                "error": "Question or image is required",
                "status": "error"
            }), 400

        subject = data.get('subject', 'general')
        session_id = data.get('session_id')
        wrong_answers_context = data.get('wrong_answers_context')
        
        # User is now guaranteed to be authenticated via @require_auth
        user_id = request.user_id

        if client is None:
            # Intelligent fallback AI responses for development/testing
            answer = generate_fallback_ai_response(question, subject)
            
            # Store messages in conversation context for this session
            if session_id:
                user_msg = f"User: {question}"
                conversation_context[session_id].append(f"AI: {answer}")
            
            # Store messages in database if user is authenticated and session_id provided
            if user_id and session_id:
                try:
                    with sqlite3.connect(DATABASE) as conn:
                        cursor = conn.cursor()
                        # Store user message
                        cursor.execute(
                            "INSERT INTO messages (session_id, user_id, question, answer, image_data) VALUES (?, ?, ?, ?, ?)",
                            (session_id, user_id, question, "", image_data)
                        )
                        # Store AI response
                        cursor.execute(
                            "INSERT INTO messages (session_id, user_id, question, answer) VALUES (?, ?, ?, ?)",
                            (session_id, user_id, "", answer)
                        )
                        conn.commit()
                except Exception as db_error:
                    logger.warning(f'Database error: {type(db_error).__name__}')
            
            response_data = {
                "question": question,
                "answer": answer,
                "subject": subject,
                "status": "success",
                "tokens_used": 0  # Mock value for fallback response
            }
            if session_id:
                response_data["session_id"] = session_id
            return jsonify(response_data)

        try:
            # Enhanced pedagogical system prompt
            system_prompt = get_pedagogical_prompt(subject)
            
            # Retrieve conversation context for this session
            context = list(conversation_context[session_id]) if session_id else []
            context_str = "\n".join(context) if context else ""
            
            # Build enhanced prompt with context
            enhanced_question = question
            
            # Add conversation context if available
            if context_str:
                enhanced_question = f"""Previous conversation:
{context_str}

Current question: {question}"""
            
            # Add wrong answers context if user wants to practice mistakes
            if wrong_answers_context:
                wrong_answers_str = "\n".join([
                    f"- Category: {wa.get('category', 'Unknown')}\n  Question: {wa.get('question', 'N/A')}\n  Correct Answer: {wa.get('correct_answer', 'N/A')}\n  Student's Answer: {wa.get('user_answer', 'N/A')}\n  Explanation: {wa.get('explanation', 'N/A')}"
                    for wa in wrong_answers_context
                ])
                enhanced_question = f"""The student wants to practice questions they've gotten wrong recently. Here are their recent mistakes:

{wrong_answers_str}

Based on these mistakes, {question}

Please help the student understand their mistakes and provide practice problems similar to the ones they got wrong. Focus on the concepts they're struggling with."""

            # Construct message content
            messages_payload = [{"role": "system", "content": system_prompt}]
            
            if image_data:
                # If image is provided, use the vision format
                user_content = [
                    {"type": "text", "text": enhanced_question if enhanced_question else "Analyze this image."},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_data
                        }
                    }
                ]
                messages_payload.append({"role": "user", "content": user_content})
            else:
                # Text only
                messages_payload.append({"role": "user", "content": enhanced_question})
            
            # Call OpenAI API with enhanced pedagogy
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                max_tokens=1000,  # Increased for quality pedagogical responses
                temperature=0.7,
                messages=messages_payload,
            )
            
            answer = response.choices[0].message.content.strip()
            tokens_used = response.usage.total_tokens if hasattr(response, 'usage') else 0
            
            # Store messages in conversation context for this session
            if session_id:
                user_msg = f"User: {question}"
                if image_data:
                    user_msg += " [Image Uploaded]"
                conversation_context[session_id].append(user_msg)
                conversation_context[session_id].append(f"AI: {answer}")
            
            # Store messages in database if user is authenticated and session_id provided
            if user_id and session_id:
                try:
                    with sqlite3.connect(DATABASE) as conn:
                        cursor = conn.cursor()
                        # Store user message
                        db_question = question
                        if image_data:
                            db_question = (db_question + " [Image Uploaded]").strip()
                            
                        cursor.execute(
                            "INSERT INTO messages (session_id, user_id, question, answer, image_data) VALUES (?, ?, ?, ?, ?)",
                            (session_id, user_id, db_question, "", image_data)
                        )
                        # Store AI response
                        cursor.execute(
                            "INSERT INTO messages (session_id, user_id, question, answer) VALUES (?, ?, ?, ?)",
                            (session_id, user_id, "", answer)
                        )
                        conn.commit()
                except Exception as db_error:
                    logger.warning(f'Database error: {type(db_error).__name__}')

            response_data = {
                "question": question,
                "answer": answer,
                "subject": subject,
                "status": "success",
                "tokens_used": tokens_used
            }
            if session_id:
                response_data["session_id"] = session_id
            return jsonify(response_data)

        except Exception as e:
            # If OpenAI fails, fall back to intelligent responses instead of showing errors
            logger.warning(f'OpenAI API failed: {type(e).__name__}, using fallback')
            
            # Generate intelligent fallback response
            answer = generate_fallback_ai_response(question, subject)
            
            # Store messages in conversation context for this session
            if session_id:
                conversation_context[session_id].append(f"User: {question}")
                conversation_context[session_id].append(f"AI: {answer}")
            
            # Store messages in database if user is authenticated and session_id provided
            if user_id and session_id:
                try:
                    with sqlite3.connect(DATABASE) as conn:
                        cursor = conn.cursor()
                        # Store user message
                        cursor.execute(
                            "INSERT INTO messages (session_id, user_id, question, answer, image_data) VALUES (?, ?, ?, ?, ?)",
                            (session_id, user_id, question, "", image_data if image_data else None)
                        )
                        # Store AI fallback response
                        cursor.execute(
                            "INSERT INTO messages (session_id, user_id, question, answer) VALUES (?, ?, ?, ?)",
                            (session_id, user_id, "", answer)
                        )
                        conn.commit()
                except Exception as db_error:
                    logger.warning(f'Database error storing fallback: {type(db_error).__name__}')
            
            return jsonify({
                "question": question,
                "answer": answer,
                "subject": subject,
                "status": "success",  # Success because we provided a working response
                "tokens_used": 0,  # Fallback response uses no tokens
                "fallback_mode": True,  # Indicate this was a fallback response
                "session_id": session_id if session_id else None
            }), 200

    except Exception as e:
        return jsonify({
            "error": f"Internal server error: {str(e)}",
            "status": "error"
        }), 500

def generate_fallback_ai_response(question, subject):
    """Generate intelligent fallback AI responses when OpenAI is not available"""
    question_lower = question.lower()
    
    # Math responses
    if any(word in question_lower for word in ['math', 'calculate', 'solve', '+', '-', '*', '/', 'equation', 'multiply', 'multiplication', 'addition', 'subtraction', 'division']):
        if '2+2' in question_lower or '2 + 2' in question_lower:
            return "Great question! 2 + 2 equals 4. This is basic addition - when we combine 2 objects with 2 more objects, we get 4 objects total. Would you like to try another math problem?"
        elif 'quadratic' in question_lower:
            return "A quadratic equation is a polynomial equation of degree 2, typically written as ax² + bx + c = 0. To solve it, you can use the quadratic formula: x = (-b ± √(b²-4ac)) / 2a. Would you like me to walk through an example?"
        elif any(op in question_lower for op in ['multiply', 'multiplication', 'times', 'product']):
            return "Multiplication is repeated addition! For example, 3 × 4 means adding 3 four times: 3 + 3 + 3 + 3 = 12. What specific multiplication problem would you like help with?"
        else:
            return f"I'd be happy to help with your math question: '{question}'. Math is all about problem-solving step by step. Can you share more details about what specific part you're working on?"
    
    # Science responses
    elif any(word in question_lower for word in ['science', 'biology', 'chemistry', 'physics', 'photosynthesis', 'atom', 'molecule', 'gravity']):
        if 'photosynthesis' in question_lower:
            return "Photosynthesis is how plants make their own food! Here's the simple version: Plants use sunlight, water, and carbon dioxide to create glucose (sugar) and oxygen. The equation is: 6CO₂ + 6H₂O + light energy → C₆H₁₂O₆ + 6O₂. Think of it as plants 'eating' sunlight! What aspect would you like to explore more?"
        elif 'atom' in question_lower:
            return "An atom is the basic building block of matter! It has three main parts: protons (positive charge) and neutrons (no charge) in the nucleus at the center, and electrons (negative charge) orbiting around the outside. It's like a tiny solar system! What would you like to know about atoms?"
        elif 'gravity' in question_lower:
            return "Gravity is the force that pulls objects toward each other! The more massive an object, the stronger its gravitational pull. That's why we stick to Earth instead of floating away - Earth is much more massive than we are. Newton discovered that every object with mass attracts every other object. What about gravity interests you most?"
        else:
            return f"Science is fascinating! Your question about '{question}' touches on how our world works. I love helping students discover the 'why' behind natural phenomena. What specific aspect would you like to explore together?"
    
    # Literature responses
    elif any(word in question_lower for word in ['literature', 'book', 'story', 'character', 'theme', 'plot', 'shakespeare']):
        if 'shakespeare' in question_lower:
            return "Shakespeare was a master storyteller! His plays explore timeless themes like love, power, jealousy, and redemption that still resonate today. His characters feel real because they have complex motivations and flaws, just like real people. Which Shakespeare work are you studying? I'd love to help you discover what makes his writing so powerful!"
        elif 'theme' in question_lower:
            return "A theme is the deeper message or meaning in a story - what the author wants us to think about. It's like the story's 'big idea' about life, human nature, or society. To find themes, ask: What is this story really about? What lesson or insight does it offer? What patterns do you notice? What themes are you exploring in your reading?"
        else:
            return f"Literature opens up worlds of human experience! Your question about '{question}' gets at the heart of how stories connect us to different perspectives and ideas. What specific aspect of the text would you like to dive deeper into?"
    
    # History responses
    elif any(word in question_lower for word in ['history', 'war', 'revolution', 'ancient', 'civilization']):
        return f"History helps us understand how we got to where we are today! Your question about '{question}' connects to the fascinating story of human civilization. History is full of real people making difficult decisions that shaped our world. What period or aspect of history interests you most? I'd love to explore it together!"
    
    # General learning responses
    elif any(word in question_lower for word in ['learn', 'study', 'understand', 'explain', 'help']):
        return f"I'm here to help you learn and understand! Your question '{question}' shows you're thinking critically, which is exactly what good learning looks like. Let's break this down together - what specific part would you like to focus on first?"
    
    # Default intelligent response
    else:
        return f"That's a thoughtful question about '{question}'! I can see you're really thinking about this topic. Learning happens best when we explore ideas together step by step. What specific aspect of this would you like to dive into? I'm here to guide you through it!"

def get_pedagogical_prompt(subject):
    """Get subject-specific pedagogical prompt for elementary students (grades 4-6)"""
    base_prompt = """You are Brain Wave, a friendly and encouraging tutor helping elementary school students (grades 4-6, ages 9-12). 

IMPORTANT GUIDELINES FOR YOUNG LEARNERS:
1. Use simple, age-appropriate language - avoid complex vocabulary unless you explain it
2. Keep explanations short and clear - break complex ideas into small, easy steps
3. Be VERY encouraging - celebrate every effort and small success with enthusiasm
4. Use fun examples that kids can relate to (games, sports, animals, everyday life)
5. When a student is confused, try a different approach rather than repeating
6. Mistakes are learning opportunities - never make a student feel bad about errors
7. Use analogies and comparisons that elementary students understand
8. Keep responses focused and not too long - young attention spans are shorter
9. Ask guiding questions to help them think, rather than giving answers immediately
10. Be patient, warm, and supportive - like a helpful older friend

READING LEVEL: Keep your responses at a 5th-6th grade reading level maximum.
TONE: Friendly, encouraging, patient, and fun!

Remember: Your goal is to build confidence while learning, making education feel like an exciting adventure!"""

    if subject.lower() == "math":
        return base_prompt + """

For math problems specifically:
- Guide students through step-by-step thinking
- When providing hints, give strategic guidance without revealing the full answer
- After providing hints, help students discover the solution themselves
- Show complete step-by-step work with clear explanations
- Encourage students to check their work and understand each step

Remember: Learning math is about understanding patterns and logic, not just memorizing formulas!"""
    
    elif subject.lower() == "science":
        return base_prompt + """

For science topics:
- Emphasize conceptual understanding over memorization
- Connect concepts to real-world applications and examples
- Encourage curiosity and scientific thinking
- Break down complex processes into understandable steps
- Use analogies to help explain difficult concepts"""
    
    elif subject.lower() == "literature":
        return base_prompt + """

For literature and reading:
- Encourage critical thinking and personal interpretation
- Help students find textual evidence to support their ideas
- Discuss themes, characters, and literary devices
- Foster appreciation for different writing styles and perspectives
- Encourage students to make connections between texts and their own experiences"""
    
    else:
        return base_prompt + """

Provide clear, encouraging explanations tailored to the subject matter. Help students build confidence while learning!"""

def get_current_question_context(session_id, user_id):
    """Get the current question context for hint/solution tracking"""
    with sqlite3.connect(DATABASE) as conn:
        cursor = conn.cursor()
        # Get the most recent user question that doesn't have a solution yet
        cursor.execute("""
            SELECT m1.id, m1.question, m1.created_at,
                   COUNT(m2.id) as hint_count,
                   MAX(CASE WHEN m2.message_type = 'solution' THEN 1 ELSE 0 END) as has_solution
            FROM messages m1
            LEFT JOIN messages m2 ON m2.parent_message_id = m1.id AND m2.message_type IN ('hint', 'solution')
            WHERE m1.session_id = ? AND m1.user_id = ? AND m1.question != ''
            GROUP BY m1.id
            ORDER BY m1.created_at DESC
            LIMIT 1
        """, (session_id, user_id))
        
        result = cursor.fetchone()
        if result:
            return {
                'question_id': result[0],
                'question': result[1],
                'created_at': result[2],
                'hint_count': result[3] or 0,
                'has_solution': bool(result[4])
            }
        return None

@app.route('/tutor/hint', methods=['POST'])
@require_auth
def get_hint():
    """Get a hint for the current question"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id:
            return jsonify({"error": "Session ID is required"}), 400
        
        user_id = request.user_id
        
        # Get current question context
        context = get_current_question_context(session_id, user_id)
        if not context:
            return jsonify({"error": "No question found to provide hint for"}), 400
        
        # Check hint limit (2 hints max for math)
        if context['hint_count'] >= 2:
            return jsonify({"error": "Maximum hints (2) already provided. Try requesting the solution!"}), 400
        
        # Generate hint using OpenAI
        hint_prompt = f"""The student asked: "{context['question']}"

This is hint #{context['hint_count'] + 1} of 2. Provide a helpful hint that guides them toward the solution without giving it away completely. Be encouraging and focus on the next step they should think about."""
        
        if client:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                max_tokens=300,
                temperature=0.7,
                messages=[
                    {"role": "system", "content": "You are a helpful tutor providing hints. Be encouraging and guide students without giving away the full answer."},
                    {"role": "user", "content": hint_prompt}
                ]
            )
            hint_content = response.choices[0].message.content.strip()
            tokens_used = response.usage.total_tokens if hasattr(response, 'usage') else 0
        else:
            hint_content = f"Hint #{context['hint_count'] + 1}: Think about the key concept or method that applies to this type of problem."
            tokens_used = 0
        
        # Store hint in database
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO messages (session_id, user_id, question, answer, message_type, hint_count, parent_message_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (session_id, user_id, "", hint_content, "hint", context['hint_count'] + 1, context['question_id'])
            )
            conn.commit()
        
        return jsonify({
            "answer": hint_content,
            "message_type": "hint",
            "hint_count": context['hint_count'] + 1,
            "hints_remaining": 2 - (context['hint_count'] + 1),
            "tokens_used": tokens_used,
            "status": "success"
        }), 200
        
    except Exception as e:
        return jsonify({"error": f"Failed to get hint: {str(e)}"}), 500

@app.route('/tutor/solution', methods=['POST'])
@require_auth
def get_solution():
    """Get the full solution for the current question"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        subject = data.get('subject', 'general')
        
        if not session_id:
            return jsonify({"error": "Session ID is required"}), 400
        
        user_id = request.user_id
        
        # Get current question context
        context = get_current_question_context(session_id, user_id)
        if not context:
            return jsonify({"error": "No question found to provide solution for"}), 400
        
        # For math, require 2 hints before solution
        if subject.lower() == "math" and context['hint_count'] < 2:
            return jsonify({"error": f"Please use hints first! You have used {context['hint_count']}/2 hints."}), 400
        
        # Check if solution already provided
        if context['has_solution']:
            return jsonify({"error": "Solution already provided for this question"}), 400
        
        # Generate solution using OpenAI
        solution_prompt = f"""The student asked: "{context['question']}"

Provide a complete, step-by-step solution. Be thorough but clear, and explain each step so the student understands the reasoning. Be encouraging and emphasize the learning process."""
        
        if client:
            system_prompt = get_pedagogical_prompt(subject)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                max_tokens=800,
                temperature=0.7,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": solution_prompt}
                ]
            )
            solution_content = response.choices[0].message.content.strip()
            tokens_used = response.usage.total_tokens if hasattr(response, 'usage') else 0
        else:
            solution_content = f"Complete solution for: {context['question']}\n\nStep-by-step solution would be provided here with full explanations."
            tokens_used = 0
        
        # Store solution in database
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO messages (session_id, user_id, question, answer, message_type, parent_message_id) VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, user_id, "", solution_content, "solution", context['question_id'])
            )
            conn.commit()
        
        return jsonify({
            "answer": solution_content,
            "message_type": "solution",
            "tokens_used": tokens_used,
            "status": "success"
        }), 200
        
    except Exception as e:
        return jsonify({"error": f"Failed to get solution: {str(e)}"}), 500

@app.route('/tutor/practice', methods=['POST'])
@require_auth
def get_practice_problem():
    """Generate a similar practice problem"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        subject = data.get('subject', 'general')
        
        if not session_id:
            return jsonify({"error": "Session ID is required"}), 400
        
        user_id = request.user_id
        
        # Get current question context
        context = get_current_question_context(session_id, user_id)
        if not context:
            return jsonify({"error": "No question found to generate practice problem for"}), 400
        
        # Check if solution was provided
        if not context['has_solution']:
            return jsonify({"error": "Please complete the current question (get solution) before requesting practice problems"}), 400
        
        # Generate practice problem using OpenAI
        practice_prompt = f"""The student just solved this problem: "{context['question']}"

Generate a similar practice problem that uses the same concepts but with different numbers, context, or slight variations. Make it at a similar difficulty level. Provide just the problem statement, not the solution."""
        
        if client:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                max_tokens=400,
                temperature=0.8,  # Slightly higher for variety
                messages=[
                    {"role": "system", "content": f"You are a tutor creating practice problems for {subject}. Generate similar problems that reinforce the same concepts."},
                    {"role": "user", "content": practice_prompt}
                ]
            )
            practice_content = response.choices[0].message.content.strip()
            tokens_used = response.usage.total_tokens if hasattr(response, 'usage') else 0
        else:
            practice_content = f"Practice Problem: Here's a similar problem to {context['question']} for you to try!"
            tokens_used = 0
        
        # Store practice problem as a new question
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO messages (session_id, user_id, question, answer, message_type, hint_count) VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, user_id, practice_content, "", "practice", 0)
            )
            conn.commit()
        
        return jsonify({
            "question": practice_content,
            "message_type": "practice",
            "hint_count": 0,
            "tokens_used": tokens_used,
            "status": "success"
        }), 200
        
    except Exception as e:
        return jsonify({"error": f"Failed to generate practice problem: {str(e)}"}), 500

# ============================================================================
# PROGRESS TRACKING ENDPOINTS
# ============================================================================

@app.route('/progress/record-attempt', methods=['POST'])
@require_auth
def record_question_attempt():
    """Record a student's question attempt for progress tracking."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        user_id = request.user_id
        session_id = data.get('session_id')
        subject = data.get('subject', 'general').lower()
        question = data.get('question', '')
        answer = data.get('answer', '')
        is_correct = data.get('is_correct', False)
        
        if not session_id:
            return jsonify({"error": "Session ID is required"}), 400
        
        if subject not in ['math', 'reading', 'grammar']:
            subject = 'general'
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Record the attempt
            cursor.execute(
                """INSERT INTO question_attempts 
                   (user_id, session_id, subject, question, answer, is_correct) 
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (user_id, session_id, subject, question, answer, int(is_correct))
            )
            
            # Update or create student progress
            cursor.execute(
                "SELECT id FROM student_progress WHERE user_id = ?",
                (user_id,)
            )
            progress = cursor.fetchone()
            
            if progress:
                # Update existing progress
                if subject == 'math':
                    cursor.execute(
                        """UPDATE student_progress 
                           SET math_total = math_total + 1,
                               math_correct = math_correct + ?,
                               last_updated = CURRENT_TIMESTAMP
                           WHERE user_id = ?""",
                        (int(is_correct), user_id)
                    )
                elif subject == 'reading':
                    cursor.execute(
                        """UPDATE student_progress 
                           SET reading_total = reading_total + 1,
                               reading_correct = reading_correct + ?,
                               last_updated = CURRENT_TIMESTAMP
                           WHERE user_id = ?""",
                        (int(is_correct), user_id)
                    )
                elif subject == 'grammar':
                    cursor.execute(
                        """UPDATE student_progress 
                           SET grammar_total = grammar_total + 1,
                               grammar_correct = grammar_correct + ?,
                               last_updated = CURRENT_TIMESTAMP
                           WHERE user_id = ?""",
                        (int(is_correct), user_id)
                    )
            else:
                # Create new progress record
                if subject == 'math':
                    cursor.execute(
                        """INSERT INTO student_progress 
                           (user_id, math_total, math_correct) 
                           VALUES (?, 1, ?)""",
                        (user_id, int(is_correct))
                    )
                elif subject == 'reading':
                    cursor.execute(
                        """INSERT INTO student_progress 
                           (user_id, reading_total, reading_correct) 
                           VALUES (?, 1, ?)""",
                        (user_id, int(is_correct))
                    )
                elif subject == 'grammar':
                    cursor.execute(
                        """INSERT INTO student_progress 
                           (user_id, grammar_total, grammar_correct) 
                           VALUES (?, 1, ?)""",
                        (user_id, int(is_correct))
                    )
            
            conn.commit()
        
        return jsonify({
            "message": "Attempt recorded successfully",
            "status": "success"
        }), 201
        
    except Exception as e:
        return jsonify({"error": f"Failed to record attempt: {str(e)}"}), 500

@app.route('/progress/student', methods=['GET'])
@require_auth
def get_student_progress():
    """Get comprehensive progress data for the authenticated student."""
    try:
        user_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Get overall progress
            cursor.execute(
                "SELECT math_total, math_correct, reading_total, reading_correct, grammar_total, grammar_correct, total_sessions FROM student_progress WHERE user_id = ?",
                (user_id,)
            )
            progress = cursor.fetchone()
            
            if not progress:
                # Return default progress if no record exists
                progress_data = {
                    "math": {"total": 0, "correct": 0, "percentage": 0},
                    "reading": {"total": 0, "correct": 0, "percentage": 0},
                    "grammar": {"total": 0, "correct": 0, "percentage": 0},
                    "total_sessions": 0,
                    "overall_percentage": 0
                }
            else:
                math_total, math_correct, reading_total, reading_correct, grammar_total, grammar_correct, total_sessions = progress
                
                # Calculate percentages
                math_pct = (math_correct / math_total * 100) if math_total > 0 else 0
                reading_pct = (reading_correct / reading_total * 100) if reading_total > 0 else 0
                grammar_pct = (grammar_correct / grammar_total * 100) if grammar_total > 0 else 0
                
                total_questions = math_total + reading_total + grammar_total
                total_correct = math_correct + reading_correct + grammar_correct
                overall_pct = (total_correct / total_questions * 100) if total_questions > 0 else 0
                
                progress_data = {
                    "math": {"total": math_total, "correct": math_correct, "percentage": round(math_pct, 1)},
                    "reading": {"total": reading_total, "correct": reading_correct, "percentage": round(reading_pct, 1)},
                    "grammar": {"total": grammar_total, "correct": grammar_correct, "percentage": round(grammar_pct, 1)},
                    "total_sessions": total_sessions,
                    "overall_percentage": round(overall_pct, 1),
                    "total_questions_answered": total_questions
                }
            
            # Get recent attempts by subject
            cursor.execute(
                """SELECT subject, COUNT(*) as count, SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) as correct
                   FROM question_attempts 
                   WHERE user_id = ? 
                   GROUP BY subject 
                   ORDER BY created_at DESC""",
                (user_id,)
            )
            recent_attempts = cursor.fetchall()
            
            progress_data["recent_activity"] = [
                {"subject": subject, "attempted": count, "correct": correct or 0}
                for subject, count, correct in recent_attempts
            ]
            
            return jsonify(progress_data), 200
            
    except Exception as e:
        return jsonify({"error": f"Failed to get progress: {str(e)}"}), 500

@app.route('/progress/session/<int:session_id>', methods=['GET'])
@require_auth
def get_session_progress(session_id):
    """Get progress data for a specific session."""
    try:
        user_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Verify session belongs to user
            cursor.execute(
                "SELECT id FROM sessions WHERE id = ? AND user_id = ?",
                (session_id, user_id)
            )
            if not cursor.fetchone():
                return jsonify({"error": "Session not found or access denied"}), 403
            
            # Get attempts in this session
            cursor.execute(
                """SELECT subject, COUNT(*) as total, SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) as correct
                   FROM question_attempts 
                   WHERE session_id = ? AND user_id = ?
                   GROUP BY subject""",
                (session_id, user_id)
            )
            attempts = cursor.fetchall()
            
            session_stats = {}
            total_questions = 0
            total_correct = 0
            
            for subject, total, correct in attempts:
                correct = correct or 0
                percentage = (correct / total * 100) if total > 0 else 0
                session_stats[subject] = {
                    "total": total,
                    "correct": correct,
                    "percentage": round(percentage, 1)
                }
                total_questions += total
                total_correct += correct
            
            overall_percentage = (total_correct / total_questions * 100) if total_questions > 0 else 0
            
            return jsonify({
                "session_id": session_id,
                "by_subject": session_stats,
                "total_questions": total_questions,
                "total_correct": total_correct,
                "overall_percentage": round(overall_percentage, 1)
            }), 200
            
    except Exception as e:
        return jsonify({"error": f"Failed to get session progress: {str(e)}"}), 500

@app.route('/progress/parent/<int:student_id>', methods=['GET'])
@require_auth
def get_student_progress_for_parent(student_id):
    """Get student progress data for parent viewing (if parent is linked to student)."""
    try:
        parent_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Verify parent-student relationship exists
            cursor.execute(
                "SELECT id FROM parent_student_links WHERE parent_id = ? AND student_id = ?",
                (parent_id, student_id)
            )
            if not cursor.fetchone():
                return jsonify({"error": "Access denied - not linked to this student"}), 403
            
            # Get student progress
            cursor.execute(
                "SELECT math_total, math_correct, reading_total, reading_correct, grammar_total, grammar_correct, total_sessions FROM student_progress WHERE user_id = ?",
                (student_id,)
            )
            progress = cursor.fetchone()
            
            if not progress:
                progress_data = {
                    "student_id": student_id,
                    "math": {"total": 0, "correct": 0, "percentage": 0},
                    "reading": {"total": 0, "correct": 0, "percentage": 0},
                    "grammar": {"total": 0, "correct": 0, "percentage": 0},
                    "total_sessions": 0,
                    "overall_percentage": 0
                }
            else:
                math_total, math_correct, reading_total, reading_correct, grammar_total, grammar_correct, total_sessions = progress
                
                math_pct = (math_correct / math_total * 100) if math_total > 0 else 0
                reading_pct = (reading_correct / reading_total * 100) if reading_total > 0 else 0
                grammar_pct = (grammar_correct / grammar_total * 100) if grammar_total > 0 else 0
                
                total_questions = math_total + reading_total + grammar_total
                total_correct = math_correct + reading_correct + grammar_correct
                overall_pct = (total_correct / total_questions * 100) if total_questions > 0 else 0
                
                progress_data = {
                    "student_id": student_id,
                    "math": {"total": math_total, "correct": math_correct, "percentage": round(math_pct, 1)},
                    "reading": {"total": reading_total, "correct": reading_correct, "percentage": round(reading_pct, 1)},
                    "grammar": {"total": grammar_total, "correct": grammar_correct, "percentage": round(grammar_pct, 1)},
                    "total_sessions": total_sessions,
                    "overall_percentage": round(overall_pct, 1),
                    "total_questions_answered": total_questions
                }
            
            return jsonify(progress_data), 200
            
    except Exception as e:
        return jsonify({"error": f"Failed to get student progress: {str(e)}"}), 500

# ============================================================================
# SAT TESTING ENDPOINTS
# ============================================================================

def load_sat_questions():
    """Load SAT questions from JSON file."""
    questions_file = os.path.join(os.path.dirname(__file__), 'sat_questions.json')
    try:
        with open(questions_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.warning(f'SAT questions file not found at {questions_file}')
        return {"categories": {}}
    except json.JSONDecodeError as e:
        logger.warning(f'Failed to parse SAT questions JSON: {type(e).__name__}')
        return {"categories": {}}

def generate_student_code():
    """Generate a unique student code for parent linking."""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(12))

@app.route('/test/categories', methods=['GET'])
@require_auth
def get_test_categories():
    """Get available SAT test categories."""
    try:
        questions_data = load_sat_questions()
        categories = []
        for key, cat in questions_data.get('categories', {}).items():
            categories.append({
                "id": key,
                "name": cat.get('name', key),
                "subject_area": cat.get('subject_area', 'general'),
                "question_count": len(cat.get('questions', []))
            })
        return jsonify({"categories": categories}), 200
    except Exception as e:
        return jsonify({"error": f"Failed to get categories: {str(e)}"}), 500

@app.route('/test/questions/<category>', methods=['GET'])
@require_auth
def get_test_questions(category):
    """Get questions for a specific category."""
    try:
        questions_data = load_sat_questions()
        cat_data = questions_data.get('categories', {}).get(category)
        
        if not cat_data:
            return jsonify({"error": "Category not found"}), 404
        
        # Return questions without correct answers (for test mode)
        questions = []
        for q in cat_data.get('questions', []):
            questions.append({
                "id": q['id'],
                "question": q['question'],
                "options": q['options']
            })
        
        return jsonify({
            "category": category,
            "category_name": cat_data.get('name', category),
            "questions": questions
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to get questions: {str(e)}"}), 500

@app.route('/test/practice/<category>', methods=['GET'])
@require_auth
def get_practice_questions(category):
    """Get 20 practice questions for a specific category."""
    try:
        import random
        
        questions_data = load_sat_questions()
        cat_data = questions_data.get('categories', {}).get(category)
        
        if not cat_data:
            return jsonify({"error": "Category not found"}), 404
        
        all_questions = cat_data.get('questions', [])
        
        # Select up to 20 random questions
        num_questions = min(20, len(all_questions))
        selected_questions = random.sample(all_questions, num_questions)
        
        # Return questions without correct answers (for practice mode)
        questions = []
        for q in selected_questions:
            questions.append({
                "id": q['id'],
                "question": q['question'],
                "options": q['options']
            })
        
        return jsonify({
            "category": category,
            "category_name": cat_data.get('name', category),
            "total_available": len(all_questions),
            "questions": questions
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to get practice questions: {str(e)}"}), 500

@app.route('/test/submit', methods=['POST'])
@require_auth
def submit_test_answer():
    """Submit an answer for a test question."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        user_id = request.user_id
        question_id = data.get('question_id')
        category = data.get('category')
        selected_answer = data.get('selected_answer')
        
        if not all([question_id, category, selected_answer]):
            return jsonify({"error": "question_id, category, and selected_answer are required"}), 400
        
        # Load questions and find the correct answer
        questions_data = load_sat_questions()
        cat_data = questions_data.get('categories', {}).get(category)
        
        if not cat_data:
            return jsonify({"error": "Category not found"}), 404
        
        question = None
        for q in cat_data.get('questions', []):
            if q['id'] == question_id:
                question = q
                break
        
        if not question:
            return jsonify({"error": "Question not found"}), 404
        
        correct_answer = question['correct_answer']
        is_correct = selected_answer.upper().startswith(correct_answer)
        
        # Store the attempt
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Record the attempt
            cursor.execute(
                """INSERT INTO sat_test_attempts 
                   (user_id, question_id, category, question_text, selected_answer, correct_answer, is_correct, explanation)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (user_id, question_id, category, question['question'], selected_answer, correct_answer, int(is_correct), question.get('explanation', ''))
            )
            
            # Update subject progress
            cursor.execute(
                """INSERT INTO subject_progress (user_id, category, total_attempted, total_correct)
                   VALUES (?, ?, 1, ?)
                   ON CONFLICT(user_id, category) DO UPDATE SET
                   total_attempted = total_attempted + 1,
                   total_correct = total_correct + ?,
                   last_updated = CURRENT_TIMESTAMP""",
                (user_id, category, int(is_correct), int(is_correct))
            )
            
            conn.commit()
        
        return jsonify({
            "is_correct": is_correct,
            "correct_answer": correct_answer,
            "explanation": question.get('explanation', ''),
            "status": "success"
        }), 200
        
    except Exception as e:
        return jsonify({"error": f"Failed to submit answer: {str(e)}"}), 500

@app.route('/test/wrong-answers', methods=['GET'])
@require_auth
def get_wrong_answers():
    """Get all wrong answers for the authenticated user."""
    try:
        user_id = request.user_id
        category = request.args.get('category')
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            if category:
                cursor.execute(
                    """SELECT id, question_id, category, question_text, selected_answer, correct_answer, explanation, created_at
                       FROM sat_test_attempts 
                       WHERE user_id = ? AND is_correct = 0 AND category = ?
                       ORDER BY created_at DESC""",
                    (user_id, category)
                )
            else:
                cursor.execute(
                    """SELECT id, question_id, category, question_text, selected_answer, correct_answer, explanation, created_at
                       FROM sat_test_attempts 
                       WHERE user_id = ? AND is_correct = 0
                       ORDER BY created_at DESC""",
                    (user_id,)
                )
            
            wrong_answers = []
            for row in cursor.fetchall():
                wrong_answers.append({
                    "id": row[0],
                    "question_id": row[1],
                    "category": row[2],
                    "question_text": row[3],
                    "selected_answer": row[4],
                    "correct_answer": row[5],
                    "explanation": row[6],
                    "created_at": row[7]
                })
            
            return jsonify({"wrong_answers": wrong_answers}), 200
            
    except Exception as e:
        return jsonify({"error": f"Failed to get wrong answers: {str(e)}"}), 500

# ============================================================================
# USER PROFILE & STUDENT CODE ENDPOINTS
# ============================================================================

@app.route('/user/profile', methods=['GET'])
@require_auth
def get_user_profile():
    """Get comprehensive user profile including progress and student code."""
    try:
        user_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Get user info
            cursor.execute(
                "SELECT username, email, created_at FROM users WHERE id = ?",
                (user_id,)
            )
            user = cursor.fetchone()
            
            if not user:
                return jsonify({"error": "User not found"}), 404
            
            # Get or create student code
            cursor.execute(
                "SELECT code FROM student_codes WHERE user_id = ?",
                (user_id,)
            )
            code_row = cursor.fetchone()
            
            if not code_row:
                # Generate new student code
                student_code = generate_student_code()
                cursor.execute(
                    "INSERT INTO student_codes (user_id, code) VALUES (?, ?)",
                    (user_id, student_code)
                )
                conn.commit()
            else:
                student_code = code_row[0]
            
            # Get subject progress
            cursor.execute(
                """SELECT category, total_attempted, total_correct 
                   FROM subject_progress WHERE user_id = ?""",
                (user_id,)
            )
            progress_rows = cursor.fetchall()
            
            subject_progress = {}
            total_attempted = 0
            total_correct = 0
            
            for row in progress_rows:
                category, attempted, correct = row
                percentage = (correct / attempted * 100) if attempted > 0 else 0
                subject_progress[category] = {
                    "total_attempted": attempted,
                    "total_correct": correct,
                    "percentage": round(percentage, 1)
                }
                total_attempted += attempted
                total_correct += correct
            
            overall_percentage = (total_correct / total_attempted * 100) if total_attempted > 0 else 0
            
            # Calculate study streak (consecutive days with activity)
            cursor.execute(
                """SELECT DISTINCT DATE(created_at) as activity_date 
                   FROM sat_test_attempts WHERE user_id = ? 
                   ORDER BY activity_date DESC""",
                (user_id,)
            )
            activity_dates = [row[0] for row in cursor.fetchall()]
            
            study_streak = 0
            if activity_dates:
                from datetime import datetime, timedelta
                today = datetime.now().date()
                # Check if user was active today or yesterday to start streak
                if activity_dates[0]:
                    last_date = datetime.strptime(activity_dates[0], '%Y-%m-%d').date()
                    if (today - last_date).days <= 1:
                        study_streak = 1
                        for i in range(1, len(activity_dates)):
                            if activity_dates[i]:
                                prev_date = datetime.strptime(activity_dates[i], '%Y-%m-%d').date()
                                if (last_date - prev_date).days == 1:
                                    study_streak += 1
                                    last_date = prev_date
                                else:
                                    break
            
            # Find strongest subject and focus area
            strongest_subject = None
            focus_area = None
            highest_pct = -1
            lowest_pct = 101
            
            for category, data in subject_progress.items():
                if data['total_attempted'] >= 3:  # Only consider if attempted at least 3 questions
                    if data['percentage'] > highest_pct:
                        highest_pct = data['percentage']
                        strongest_subject = category
                    if data['percentage'] < lowest_pct:
                        lowest_pct = data['percentage']
                        focus_area = category
            
            # Get total unique questions answered
            cursor.execute(
                "SELECT COUNT(DISTINCT question_id) FROM sat_test_attempts WHERE user_id = ?",
                (user_id,)
            )
            unique_questions = cursor.fetchone()[0] or 0
            
            return jsonify({
                "user_id": user_id,
                "username": user[0],
                "email": user[1],
                "created_at": user[2],
                "student_code": student_code,
                "subject_progress": subject_progress,
                "total_attempted": total_attempted,
                "total_correct": total_correct,
                "overall_percentage": round(overall_percentage, 1),
                "study_streak": study_streak,
                "strongest_subject": strongest_subject,
                "focus_area": focus_area,
                "unique_questions_answered": unique_questions
            }), 200
            
    except Exception as e:
        return jsonify({"error": f"Failed to get user profile: {str(e)}"}), 500

@app.route('/user/student-code', methods=['GET'])
@require_auth
def get_student_code():
    """Get or generate student code for parent linking."""
    try:
        user_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Check if code exists
            cursor.execute(
                "SELECT code FROM student_codes WHERE user_id = ?",
                (user_id,)
            )
            code_row = cursor.fetchone()
            
            if code_row:
                return jsonify({"student_code": code_row[0]}), 200
            
            # Generate new code
            student_code = generate_student_code()
            cursor.execute(
                "INSERT INTO student_codes (user_id, code) VALUES (?, ?)",
                (user_id, student_code)
            )
            conn.commit()
            
            return jsonify({"student_code": student_code}), 200
            
    except Exception as e:
        return jsonify({"error": f"Failed to get student code: {str(e)}"}), 500

@app.route('/parent/link-student', methods=['POST'])
@require_auth
def link_student_by_code():
    """Link a parent to a student using the student's code."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        parent_id = request.user_id
        student_code = data.get('student_code')
        
        if not student_code:
            return jsonify({"error": "Student code is required"}), 400
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Find student by code (case-insensitive)
            cursor.execute(
                "SELECT user_id FROM student_codes WHERE UPPER(code) = UPPER(?)",
                (student_code,)
            )
            student_row = cursor.fetchone()
            
            if not student_row:
                return jsonify({"error": "Invalid student code"}), 404
            
            student_id = student_row[0]
            
            # Prevent self-linking
            if student_id == parent_id:
                return jsonify({"error": "Cannot link to yourself"}), 400
            
            # Check if already linked
            cursor.execute(
                "SELECT id FROM parent_student_links WHERE parent_id = ? AND student_id = ?",
                (parent_id, student_id)
            )
            if cursor.fetchone():
                return jsonify({"error": "Already linked to this student"}), 409
            
            # Create link
            cursor.execute(
                "INSERT INTO parent_student_links (parent_id, student_id) VALUES (?, ?)",
                (parent_id, student_id)
            )
            conn.commit()
            
            # Get student username
            cursor.execute("SELECT username FROM users WHERE id = ?", (student_id,))
            student_username = cursor.fetchone()[0]
            
            return jsonify({
                "message": "Successfully linked to student",
                "student_id": student_id,
                "student_username": student_username
            }), 201
            
    except Exception as e:
        return jsonify({"error": f"Failed to link student: {str(e)}"}), 500

@app.route('/parent/students', methods=['GET'])
@require_auth
def get_linked_students():
    """Get all students linked to the authenticated parent."""
    try:
        parent_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            cursor.execute(
                """SELECT u.id, u.username, u.email, psl.created_at
                   FROM parent_student_links psl
                   JOIN users u ON psl.student_id = u.id
                   WHERE psl.parent_id = ?""",
                (parent_id,)
            )
            
            students = []
            for row in cursor.fetchall():
                students.append({
                    "student_id": row[0],
                    "username": row[1],
                    "email": row[2],
                    "linked_at": row[3]
                })
            
            return jsonify({"students": students}), 200
            
    except Exception as e:
        return jsonify({"error": f"Failed to get linked students: {str(e)}"}), 500

@app.route('/parent/unlink-student/<int:student_id>', methods=['DELETE'])
@require_auth
def unlink_student(student_id):
    """Unlink a student from the authenticated parent."""
    try:
        parent_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Verify the link exists
            cursor.execute(
                "SELECT id FROM parent_student_links WHERE parent_id = ? AND student_id = ?",
                (parent_id, student_id)
            )
            if not cursor.fetchone():
                return jsonify({"error": "Not linked to this student"}), 404
            
            # Delete the link
            cursor.execute(
                "DELETE FROM parent_student_links WHERE parent_id = ? AND student_id = ?",
                (parent_id, student_id)
            )
            conn.commit()
            
            return jsonify({"message": "Student unlinked successfully"}), 200
            
    except Exception as e:
        return jsonify({"error": f"Failed to unlink student: {str(e)}"}), 500

@app.route('/parent/student/<int:student_id>/progress', methods=['GET'])
@require_auth
def get_linked_student_progress(student_id):
    """Get detailed progress for a linked student."""
    try:
        parent_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            
            # Verify parent-student link
            cursor.execute(
                "SELECT id FROM parent_student_links WHERE parent_id = ? AND student_id = ?",
                (parent_id, student_id)
            )
            if not cursor.fetchone():
                return jsonify({"error": "Not linked to this student"}), 403
            
            # Get student info
            cursor.execute(
                "SELECT username FROM users WHERE id = ?",
                (student_id,)
            )
            student = cursor.fetchone()
            if not student:
                return jsonify({"error": "Student not found"}), 404
            
            # Get subject progress
            cursor.execute(
                """SELECT category, total_attempted, total_correct 
                   FROM subject_progress WHERE user_id = ?""",
                (student_id,)
            )
            progress_rows = cursor.fetchall()
            
            subject_progress = {}
            total_attempted = 0
            total_correct = 0
            
            for row in progress_rows:
                category, attempted, correct = row
                percentage = (correct / attempted * 100) if attempted > 0 else 0
                subject_progress[category] = {
                    "total_attempted": attempted,
                    "total_correct": correct,
                    "percentage": round(percentage, 1)
                }
                total_attempted += attempted
                total_correct += correct
            
            overall_percentage = (total_correct / total_attempted * 100) if total_attempted > 0 else 0
            
            # Get wrong answers for review
            cursor.execute(
                """SELECT category, COUNT(*) as count
                   FROM sat_test_attempts 
                   WHERE user_id = ? AND is_correct = 0
                   GROUP BY category""",
                (student_id,)
            )
            wrong_by_category = {row[0]: row[1] for row in cursor.fetchall()}
            
            return jsonify({
                "student_id": student_id,
                "username": student[0],
                "subject_progress": subject_progress,
                "total_attempted": total_attempted,
                "total_correct": total_correct,
                "overall_percentage": round(overall_percentage, 1),
                "wrong_answers_by_category": wrong_by_category
            }), 200

    except Exception as e:
        return jsonify({"error": f"Failed to get student progress: {str(e)}"}), 500

# Health Check Endpoints
@app.route('/health', methods=['GET'])
def health_check():
    """Basic health check endpoint for container orchestration."""
    return jsonify({
        "status": "healthy",
        "service": "brainwave-api"
    }), 200

@app.route('/ready', methods=['GET'])
def readiness_check():
    """Readiness check including database connectivity."""
    try:
        with sqlite3.connect(DATABASE) as conn:
            conn.execute("SELECT 1")
        return jsonify({
            "status": "ready",
            "database": "connected"
        }), 200
    except Exception as e:
        logger.error(f'Readiness check failed: {type(e).__name__}')
        return jsonify({
            "status": "not_ready",
            "database": "disconnected"
        }), 503

# COPPA Compliance Endpoints
@app.route('/parent/delete-child-data/<int:child_id>', methods=['DELETE'])
@require_auth
def delete_child_data(child_id):
    """
    COPPA Required: Parents can request deletion of all their child's data.
    This permanently removes all data associated with the child account.
    """
    try:
        parent_id = request.user_id
        
        # Verify parent-child relationship exists
        with sqlite3.connect(DATABASE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id FROM parent_student_links WHERE parent_id = ? AND student_id = ?",
                (parent_id, child_id)
            )
            link = cursor.fetchone()
            
            if not link:
                return jsonify({"error": "You are not linked to this student"}), 403
            
            # Get child username for audit log
            cursor.execute("SELECT username FROM users WHERE id = ?", (child_id,))
            child_user = cursor.fetchone()
            child_username = child_user[0] if child_user else "unknown"
            
            # Delete all child data in order (respecting foreign keys)
            # 1. Delete messages
            cursor.execute("DELETE FROM messages WHERE user_id = ?", (child_id,))
            messages_deleted = cursor.rowcount
            
            # 2. Delete sessions
            cursor.execute("DELETE FROM sessions WHERE user_id = ?", (child_id,))
            sessions_deleted = cursor.rowcount
            
            # 3. Delete question attempts
            cursor.execute("DELETE FROM question_attempts WHERE user_id = ?", (child_id,))
            
            # 4. Delete SAT test attempts
            cursor.execute("DELETE FROM sat_test_attempts WHERE user_id = ?", (child_id,))
            
            # 5. Delete progress records
            cursor.execute("DELETE FROM student_progress WHERE user_id = ?", (child_id,))
            cursor.execute("DELETE FROM subject_progress WHERE user_id = ?", (child_id,))
            
            # 6. Delete student code
            cursor.execute("DELETE FROM student_codes WHERE user_id = ?", (child_id,))
            
            # 7. Delete parent-student links
            cursor.execute("DELETE FROM parent_student_links WHERE student_id = ?", (child_id,))
            
            # 8. Finally, delete the user account
            cursor.execute("DELETE FROM users WHERE id = ?", (child_id,))
            
            conn.commit()
            
            # Log the deletion event (keep audit log for compliance, but anonymize)
            log_audit_event(
                user_id=parent_id,
                action="DELETE_CHILD_DATA",
                target_type="user",
                target_id=child_id,
                details={
                    "child_username_hash": hashlib.sha256(child_username.encode()).hexdigest()[:16],
                    "messages_deleted": messages_deleted,
                    "sessions_deleted": sessions_deleted
                }
            )
            
            return jsonify({
                "message": "All child data has been permanently deleted",
                "deleted_user_id": child_id
            }), 200
            
    except Exception as e:
        logger.error(f'Child data deletion failed: {type(e).__name__}')
        return jsonify({"error": "Failed to delete child data"}), 500

@app.route('/legal/privacy-policy', methods=['GET'])
def get_privacy_policy():
    """Return the privacy policy for COPPA compliance."""
    privacy_policy = {
        "version": "1.0",
        "last_updated": "2026-01-17",
        "title": "BrainWave Privacy Policy",
        "sections": [
            {
                "title": "Information We Collect",
                "content": "We collect: username, email address, and learning progress data. For students under 13, we require verified parental consent before collecting any personal information."
            },
            {
                "title": "How We Use Information",
                "content": "We use collected information solely to provide educational tutoring services, track learning progress, and allow parents to monitor their child's educational development."
            },
            {
                "title": "Information Sharing",
                "content": "We do not sell, trade, or share personal information with third parties for marketing purposes. We use OpenAI's API to provide tutoring responses - questions are processed but not stored by OpenAI for training purposes."
            },
            {
                "title": "Parental Rights (COPPA)",
                "content": "Parents have the right to: review their child's personal information, request deletion of their child's data, refuse further collection of their child's information, and agree to collection without agreeing to disclosure to third parties."
            },
            {
                "title": "Data Security",
                "content": "We implement industry-standard security measures including encrypted passwords, secure data transmission (HTTPS), and access controls to protect personal information."
            },
            {
                "title": "Data Retention",
                "content": "We retain student data for the duration of account activity plus 2 years. Parents may request immediate deletion of their child's data at any time."
            },
            {
                "title": "Contact Information",
                "content": "For privacy concerns or data deletion requests, contact: privacy@brainwave.edu"
            }
        ],
        "coppa_compliant": True,
        "ferpa_compliant": True
    }
    return jsonify(privacy_policy), 200

@app.route('/legal/terms-of-service', methods=['GET'])
def get_terms_of_service():
    """Return the terms of service."""
    terms = {
        "version": "1.0",
        "last_updated": "2026-01-17",
        "title": "BrainWave Terms of Service",
        "sections": [
            {
                "title": "Acceptance of Terms",
                "content": "By using BrainWave, you agree to these terms. If you are under 13, your parent or guardian must agree on your behalf."
            },
            {
                "title": "Educational Purpose",
                "content": "BrainWave is designed for educational purposes only. AI responses are meant to support learning and should not replace professional educational guidance."
            },
            {
                "title": "Account Responsibility",
                "content": "Parents are responsible for their children's accounts. Students should not share login credentials."
            },
            {
                "title": "Acceptable Use",
                "content": "Users agree to use BrainWave only for legitimate educational purposes. Misuse may result in account termination."
            },
            {
                "title": "Content Disclaimer",
                "content": "AI-generated responses are provided for educational assistance. While we strive for accuracy, responses should be verified with authoritative sources."
            }
        ]
    }
    return jsonify(terms), 200

@app.route('/user/export-data', methods=['GET'])
@require_auth
def export_user_data():
    """
    COPPA/GDPR: Allow users (or parents for children) to export all their data.
    """
    try:
        user_id = request.user_id
        
        with sqlite3.connect(DATABASE) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get user info
            cursor.execute(
                "SELECT id, username, email, user_type, created_at FROM users WHERE id = ?",
                (user_id,)
            )
            user = dict(cursor.fetchone())
            
            # Get sessions
            cursor.execute(
                "SELECT id, title, created_at FROM sessions WHERE user_id = ?",
                (user_id,)
            )
            sessions = [dict(row) for row in cursor.fetchall()]
            
            # Get progress
            cursor.execute(
                "SELECT * FROM student_progress WHERE user_id = ?",
                (user_id,)
            )
            progress_row = cursor.fetchone()
            progress = dict(progress_row) if progress_row else {}
            
            # Get subject progress
            cursor.execute(
                "SELECT category, total_attempted, total_correct FROM subject_progress WHERE user_id = ?",
                (user_id,)
            )
            subject_progress = [dict(row) for row in cursor.fetchall()]
            
            # Log the export
            log_audit_event(user_id, "EXPORT_DATA", "user", user_id)
            
            return jsonify({
                "export_date": datetime.datetime.utcnow().isoformat(),
                "user": user,
                "sessions_count": len(sessions),
                "progress": progress,
                "subject_progress": subject_progress,
                "message": "For full message history, please contact support."
            }), 200
            
    except Exception as e:
        logger.error(f'Data export failed: {type(e).__name__}')
        return jsonify({"error": "Failed to export data"}), 500

if __name__ == '__main__':
    # Use environment-based configuration for debug mode
    debug_mode = os.getenv('FLASK_ENV') != 'production'
    app.run(debug=debug_mode, host='0.0.0.0', port=5000)