from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from models import Booking, PlanSlot, WorkoutPlan, User, CoachProfile, Rating
from extensions import db

bookings_bp = Blueprint('bookings', __name__)

@bookings_bp.route('', methods=['POST'])
@jwt_required()
def create_booking():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or not data.get('slot_id') or not data.get('coach_id'):
        return jsonify({'error': 'Missing required fields'}), 400
    
    slot = PlanSlot.query.get(data['slot_id'])
    if not slot:
        return jsonify({'error': 'Slot not found'}), 404
    
    plan = WorkoutPlan.query.get(slot.plan_id)
    if plan.user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    if slot.booking_status != 'none':
        return jsonify({'error': 'Slot already booked'}), 400
    
    coach = CoachProfile.query.get(data['coach_id'])
    if not coach:
        return jsonify({'error': 'Coach not found'}), 404
    
    booking = Booking(
        slot_id=slot.id,
        coach_id=coach.id,
        user_id=user_id,
        status='confirmed'
    )
    
    slot.coach_id = coach.id
    slot.booking_status = 'confirmed'
    
    db.session.add(booking)
    db.session.commit()
    
    return jsonify({
        'message': 'Booking created successfully',
        'booking': booking.to_dict()
    }), 201

@bookings_bp.route('/my', methods=['GET'])
@jwt_required()
def get_my_bookings():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if user.role == 'coach':
        bookings = Booking.query.filter_by(
            coach_id=user.coach_profile.id
        ).order_by(Booking.booked_at.desc()).all()
    else:
        bookings = Booking.query.filter_by(
            user_id=user_id
        ).order_by(Booking.booked_at.desc()).all()
    
    return jsonify([booking.to_dict() for booking in bookings]), 200

@bookings_bp.route('/<int:booking_id>', methods=['GET'])
@jwt_required()
def get_booking_detail(booking_id):
    user_id = get_jwt_identity()
    booking = Booking.query.get(booking_id)
    
    if not booking:
        return jsonify({'error': 'Booking not found'}), 404
    
    user = User.query.get(user_id)
    if user.role == 'coach':
        if booking.coach_id != user.coach_profile.id:
            return jsonify({'error': 'Access denied'}), 403
    else:
        if booking.user_id != user_id:
            return jsonify({'error': 'Access denied'}), 403
    
    booking_dict = booking.to_dict()
    
    slot = PlanSlot.query.get(booking.slot_id)
    if slot:
        booking_dict['slot'] = slot.to_dict()
        plan = WorkoutPlan.query.get(slot.plan_id)
        if plan:
            booking_dict['week_start'] = plan.week_start.isoformat()
    
    return jsonify(booking_dict), 200

@bookings_bp.route('/<int:booking_id>/complete', methods=['POST'])
@jwt_required()
def complete_booking(booking_id):
    user_id = get_jwt_identity()
    booking = Booking.query.get(booking_id)
    
    if not booking:
        return jsonify({'error': 'Booking not found'}), 404
    
    if booking.user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    if booking.status != 'confirmed':
        return jsonify({'error': 'Only confirmed bookings can be completed'}), 400
    
    booking.status = 'completed'
    booking.completed_at = datetime.utcnow()
    
    slot = PlanSlot.query.get(booking.slot_id)
    if slot:
        slot.booking_status = 'completed'
    
    db.session.commit()
    
    return jsonify({
        'message': 'Booking completed successfully',
        'booking': booking.to_dict()
    }), 200

@bookings_bp.route('/<int:booking_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_booking(booking_id):
    user_id = get_jwt_identity()
    booking = Booking.query.get(booking_id)
    
    if not booking:
        return jsonify({'error': 'Booking not found'}), 404
    
    user = User.query.get(user_id)
    if user.role == 'coach':
        if booking.coach_id != user.coach_profile.id:
            return jsonify({'error': 'Access denied'}), 403
    else:
        if booking.user_id != user_id:
            return jsonify({'error': 'Access denied'}), 403
    
    if booking.status != 'confirmed':
        return jsonify({'error': 'Only confirmed bookings can be cancelled'}), 400
    
    booking.status = 'cancelled'
    
    slot = PlanSlot.query.get(booking.slot_id)
    if slot:
        slot.coach_id = None
        slot.booking_status = 'none'
    
    db.session.commit()
    
    return jsonify({
        'message': 'Booking cancelled successfully',
        'booking': booking.to_dict()
    }), 200
