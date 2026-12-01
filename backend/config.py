import os
import secrets

class Config:
    SECRET_KEY = os.environ.get('JWT_SECRET') or secrets.token_hex(32)
    JWT_ACCESS_TOKEN_EXPIRES = int(os.environ.get('JWT_EXPIRES', 86400 * 7))
    
    DB_DIR = os.environ.get('DB_DIR', os.path.dirname(os.path.abspath(__file__)))
    DB_NAME = os.environ.get('DB_NAME', 'life_simulator.db')
    DB_PATH = os.path.join(DB_DIR, DB_NAME)
    
    FRONTEND_DIST = os.environ.get(
        'FRONTEND_DIST',
        os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend', 'dist')
    )
    
    HOST = os.environ.get('HOST', '127.0.0.1')
    PORT = int(os.environ.get('PORT', 3001))
    DEBUG = os.environ.get('DEBUG', 'false').lower() == 'true'
    
    CORS_ORIGINS = os.environ.get(
        'CORS_ORIGINS',
        'http://localhost:5173,http://127.0.0.1:5173,http://localhost:3001,http://127.0.0.1:3001',
    )
    
    IS_PRODUCTION = os.environ.get('ENV', 'development') == 'production'


class ProductionConfig(Config):
    DEBUG = False
    IS_PRODUCTION = True


class DevelopmentConfig(Config):
    DEBUG = True


def get_config():
    env = os.environ.get('ENV', 'development')
    if env == 'production':
        return ProductionConfig
    return DevelopmentConfig
