from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from extensions import db

jwt = JWTManager()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    jwt.init_app(app)
    CORS(app)
    
    from routes.auth import auth_bp
    from routes.users import users_bp
    from routes.workouts import workouts_bp
    from routes.bookings import bookings_bp
    from routes.ratings import ratings_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(users_bp, url_prefix='/api/users')
    app.register_blueprint(workouts_bp, url_prefix='/api/workouts')
    app.register_blueprint(bookings_bp, url_prefix='/api/bookings')
    app.register_blueprint(ratings_bp, url_prefix='/api/ratings')
    
    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
        from init_data import init_categories
        init_categories()
    app.run(debug=True, host='0.0.0.0', port=5000)
