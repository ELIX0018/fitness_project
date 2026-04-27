from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import User, CoachProfile
from extensions import db

users_bp = Blueprint('users', __name__)

@users_bp.route('/coaches', methods=['GET'])
@jwt_required()
def get_coaches():
    coaches = CoachProfile.query.all()
    return jsonify([coach.to_dict() for coach in coaches]), 200

@users_bp.route('/coaches/<int:coach_id>', methods=['GET'])
@jwt_required()
def get_coach_detail(coach_id):
    coach = CoachProfile.query.get(coach_id)
    if not coach:
        return jsonify({'error': 'Coach not found'}), 404
    return jsonify(coach.to_dict()), 200

@users_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    
    if data.get('name'):
        user.name = data['name']
    if data.get('email'):
        user.email = data['email']
    if data.get('phone'):
        user.phone = data['phone']
    
    if user.role == 'coach' and user.coach_profile:
        if data.get('expertise'):
            user.coach_profile.expertise = data['expertise']
        if data.get('bio'):
            user.coach_profile.bio = data['bio']
        if data.get('experience_years') is not None:
            user.coach_profile.experience_years = data['experience_years']
    
    db.session.commit()
    
    user_dict = user.to_dict()
    if user.role == 'coach' and user.coach_profile:
        user_dict['coach_profile'] = user.coach_profile.to_dict()
    
    return jsonify(user_dict), 200
