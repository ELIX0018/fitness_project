from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models import User, CoachProfile
from extensions import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Missing required fields'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    role = data.get('role', 'user')
    if role not in ['user', 'coach']:
        return jsonify({'error': 'Invalid role'}), 400
    
    user = User(
        username=data['username'],
        role=role,
        name=data.get('name', data['username']),
        email=data.get('email'),
        phone=data.get('phone')
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.flush()
    
    if role == 'coach':
        if not data.get('expertise'):
            return jsonify({'error': 'Coach must provide expertise'}), 400
        
        coach_profile = CoachProfile(
            user_id=user.id,
            expertise=data['expertise'],
            bio=data.get('bio'),
            experience_years=data.get('experience_years', 0)
        )
        db.session.add(coach_profile)
    
    db.session.commit()
    
    access_token = create_access_token(identity=user.id)
    
    return jsonify({
        'message': 'User registered successfully',
        'access_token': access_token,
        'user': user.to_dict()
    }), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Missing username or password'}), 400
    
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid username or password'}), 401
    
    access_token = create_access_token(identity=user.id)
    
    user_dict = user.to_dict()
    if user.role == 'coach' and user.coach_profile:
        user_dict['coach_profile'] = user.coach_profile.to_dict()
    
    return jsonify({
        'message': 'Login successful',
        'access_token': access_token,
        'user': user_dict
    }), 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    user_dict = user.to_dict()
    if user.role == 'coach' and user.coach_profile:
        user_dict['coach_profile'] = user.coach_profile.to_dict()
    
    return jsonify(user_dict), 200
