import os
import logging

try:
    from google.cloud import secretmanager
    GOOGLE_CLOUD_AVAILABLE = True
except ImportError:
    GOOGLE_CLOUD_AVAILABLE = False
    secretmanager = None

class Config:
    """Base configuration class"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///chat_app.db')
    
    # Flask settings
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = True
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    
    @staticmethod
    def get_secret(secret_name, project_id=None):
        """Retrieve secret from Google Cloud Secret Manager"""
        try:
            if not GOOGLE_CLOUD_AVAILABLE:
                logging.warning("Google Cloud SDK not available, using environment variables")
                return os.environ.get(secret_name)
                
            if not project_id:
                project_id = os.environ.get('GOOGLE_CLOUD_PROJECT')
            
            if not project_id:
                logging.warning("No Google Cloud project ID found, using environment variables")
                return os.environ.get(secret_name)
            
            client = secretmanager.SecretManagerServiceClient()
            name = f"projects/{project_id}/secrets/{secret_name}/versions/latest"
            response = client.access_secret_version(request={"name": name})
            return response.payload.data.decode("UTF-8")
        except Exception as e:
            logging.warning(f"Failed to get secret {secret_name}: {e}")
            return os.environ.get(secret_name)

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False
    DATABASE_URL = 'sqlite:///chat_app.db'

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    DATABASE_URL = 'sqlite:///:memory:'
    SECRET_KEY = 'test-secret-key'
    OPENAI_API_KEY = 'test-api-key'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    
    def __init__(self):
        # Get secrets from Google Cloud Secret Manager in production
        project_id = os.environ.get('GOOGLE_CLOUD_PROJECT')
        if project_id:
            self.SECRET_KEY = self.get_secret('SECRET_KEY', project_id)
            self.OPENAI_API_KEY = self.get_secret('OPENAI_API_KEY', project_id)
            self.DATABASE_URL = self.get_secret('DATABASE_URL', project_id)

# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
