from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import Rating, Booking, CoachProfile, User
from extensions import db

ratings_bp = Blueprint('ratings', __name__)

@ratings_bp.route('', methods=['POST'])
@jwt_required()
def create_rating():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or not data.get('booking_id') or data.get('score') is None:
        return jsonify({'error': 'Missing required fields'}), 400
    
    score = data['score']
    if score < 1 or score > 5:
        return jsonify({'error': 'Score must be between 1 and 5'}), 400
    
    booking = Booking.query.get(data['booking_id'])
    if not booking:
        return jsonify({'error': 'Booking not found'}), 404
    
    if booking.user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    if booking.status != 'completed':
        return jsonify({'error': 'Only completed bookings can be rated'}), 400
    
    existing_rating = Rating.query.filter_by(booking_id=booking.id).first()
    if existing_rating:
        return jsonify({'error': 'This booking has already been rated'}), 400
    
    rating = Rating(
        booking_id=booking.id,
        coach_id=booking.coach_id,
        rater_id=user_id,
        score=score,
        comment=data.get('comment')
    )
    
    db.session.add(rating)
    db.session.commit()
    
    return jsonify({
        'message': 'Rating created successfully',
        'rating': rating.to_dict()
    }), 201

@ratings_bp.route('/coach/<int:coach_id>', methods=['GET'])
@jwt_required()
def get_coach_ratings(coach_id):
    coach = CoachProfile.query.get(coach_id)
    if not coach:
        return jsonify({'error': 'Coach not found'}), 404
    
    ratings = Rating.query.filter_by(
        coach_id=coach_id
    ).order_by(Rating.created_at.desc()).all()
    
    return jsonify({
        'coach': coach.to_dict(),
        'ratings': [rating.to_dict() for rating in ratings]
    }), 200

@ratings_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_ratings():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if user.role == 'coach':
        ratings = Rating.query.filter_by(
            coach_id=user.coach_profile.id
        ).order_by(Rating.created_at.desc()).all()
    else:
        ratings = Rating.query.filter_by(
            rater_id=user_id
        ).order_by(Rating.created_at.desc()).all()
    
    return jsonify([rating.to_dict() for rating in ratings]), 200

@ratings_bp.route('/<int:rating_id>', methods=['GET'])
@jwt_required()
def get_rating_detail(rating_id):
    user_id = get_jwt_identity()
    rating = Rating.query.get(rating_id)
    
    if not rating:
        return jsonify({'error': 'Rating not found'}), 404
    
    return jsonify(rating.to_dict()), 200

@ratings_bp.route('/<int:rating_id>', methods=['PUT'])
@jwt_required()
def update_rating(rating_id):
    user_id = get_jwt_identity()
    rating = Rating.query.get(rating_id)
    
    if not rating:
        return jsonify({'error': 'Rating not found'}), 404
    
    if rating.rater_id != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.get_json()
    
    if data.get('score') is not None:
        score = data['score']
        if score < 1 or score > 5:
            return jsonify({'error': 'Score must be between 1 and 5'}), 400
        rating.score = score
    
    if data.get('comment'):
        rating.comment = data['comment']
    
    db.session.commit()
    
    return jsonify({
        'message': 'Rating updated successfully',
        'rating': rating.to_dict()
    }), 200
