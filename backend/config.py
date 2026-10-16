import os

class Config:
    SECRET_KEY = os.environ.get('JWT_SECRET', 'change-me-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = int(os.environ.get('JWT_EXPIRES', 86400 * 7))
    
    DB_DIR = os.environ.get('DB_DIR', os.path.dirname(os.path.abspath(__file__)))
    DB_NAME = os.environ.get('DB_NAME', 'life_simulator.db')
    DB_PATH = os.path.join(DB_DIR, DB_NAME)
    
    FRONTEND_DIST = os.environ.get(
        'FRONTEND_DIST',
        os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend', 'dist')
    )
    
    HOST = os.environ.get('HOST', '0.0.0.0')
    PORT = int(os.environ.get('PORT', 3001))
    DEBUG = os.environ.get('DEBUG', 'false').lower() == 'true'
    
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*')
    
    IS_PRODUCTION = os.environ.get('ENV', 'development') == 'production'


class ProductionConfig(Config):
    DEBUG = False
    IS_PRODUCTION = True


class DevelopmentConfig(Config):
    DEBUG = True
    SECRET_KEY = 'life-simulator-secret-key-2024-dev'


def get_config():
    env = os.environ.get('ENV', 'development')
    if env == 'production':
        return ProductionConfig
    return DevelopmentConfig
