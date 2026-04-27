from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from models import (
    WorkoutCategory, WorkoutItem, WorkoutPlan, PlanSlot,
    User, CoachProfile, CoachApplication
)
from extensions import db

workouts_bp = Blueprint('workouts', __name__)

@workouts_bp.route('/categories', methods=['GET'])
@jwt_required()
def get_categories():
    categories = WorkoutCategory.query.all()
    result = []
    for cat in categories:
        cat_dict = cat.to_dict()
        cat_dict['items'] = [item.to_dict() for item in cat.items]
        result.append(cat_dict)
    return jsonify(result), 200

@workouts_bp.route('/plans', methods=['GET'])
@jwt_required()
def get_user_plans():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if user.role == 'coach':
        plans = WorkoutPlan.query.join(PlanSlot).filter(
            PlanSlot.coach_id == user.coach_profile.id
        ).all()
    else:
        plans = WorkoutPlan.query.filter_by(user_id=user_id).all()
    
    return jsonify([plan.to_dict() for plan in plans]), 200

@workouts_bp.route('/plans/<int:plan_id>', methods=['GET'])
@jwt_required()
def get_plan_detail(plan_id):
    user_id = get_jwt_identity()
    plan = WorkoutPlan.query.get(plan_id)
    
    if not plan:
        return jsonify({'error': 'Plan not found'}), 404
    
    if plan.user_id != user_id:
        user = User.query.get(user_id)
        if user.role == 'coach':
            has_access = any(slot.coach_id == user.coach_profile.id for slot in plan.slots)
            if not has_access:
                return jsonify({'error': 'Access denied'}), 403
        else:
            return jsonify({'error': 'Access denied'}), 403
    
    plan_dict = plan.to_dict()
    plan_dict['slots'] = [slot.to_dict() for slot in plan.slots]
    
    return jsonify(plan_dict), 200

@workouts_bp.route('/plans', methods=['POST'])
@jwt_required()
def create_plan():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or not data.get('week_start'):
        return jsonify({'error': 'Missing week_start'}), 400
    
    try:
        week_start = datetime.strptime(data['week_start'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
    
    existing_plan = WorkoutPlan.query.filter_by(
        user_id=user_id,
        week_start=week_start
    ).first()
    
    if existing_plan:
        return jsonify({'error': 'Plan for this week already exists'}), 400
    
    plan = WorkoutPlan(
        user_id=user_id,
        week_start=week_start,
        status=data.get('status', 'draft')
    )
    
    db.session.add(plan)
    db.session.flush()
    
    time_slots = ['上午', '下午', '晚上']
    for day in range(7):
        for time_slot in time_slots:
            slot = PlanSlot(
                plan_id=plan.id,
                day_of_week=day,
                time_slot=time_slot,
                duration_minutes=60
            )
            db.session.add(slot)
    
    db.session.commit()
    
    plan_dict = plan.to_dict()
    plan_dict['slots'] = [slot.to_dict() for slot in plan.slots]
    
    return jsonify(plan_dict), 201

@workouts_bp.route('/slots/<int:slot_id>', methods=['PUT'])
@jwt_required()
def update_slot(slot_id):
    user_id = get_jwt_identity()
    slot = PlanSlot.query.get(slot_id)
    
    if not slot:
        return jsonify({'error': 'Slot not found'}), 404
    
    plan = WorkoutPlan.query.get(slot.plan_id)
    if plan.user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.get_json()
    
    if data.get('workout_item_id'):
        item = WorkoutItem.query.get(data['workout_item_id'])
        if item:
            slot.workout_item_id = item.id
            slot.workout_item_name = item.name
            slot.category_name = item.category.name
    
    if data.get('duration_minutes'):
        slot.duration_minutes = data['duration_minutes']
    if data.get('notes'):
        slot.notes = data['notes']
    
    db.session.commit()
    
    return jsonify(slot.to_dict()), 200

@workouts_bp.route('/slots/<int:slot_id>/publish', methods=['POST'])
@jwt_required()
def publish_slot(slot_id):
    user_id = get_jwt_identity()
    slot = PlanSlot.query.get(slot_id)
    
    if not slot:
        return jsonify({'error': 'Slot not found'}), 404
    
    plan = WorkoutPlan.query.get(slot.plan_id)
    if plan.user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    slot.is_published = True
    db.session.commit()
    
    return jsonify({
        'message': 'Slot published to hall',
        'slot': slot.to_dict()
    }), 200

@workouts_bp.route('/hall', methods=['GET'])
@jwt_required()
def get_published_slots():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if user.role != 'coach':
        return jsonify({'error': 'Only coaches can view the hall'}), 403
    
    published_slots = PlanSlot.query.filter_by(
        is_published=True,
        booking_status='none'
    ).all()
    
    result = []
    for slot in published_slots:
        slot_dict = slot.to_dict()
        plan = WorkoutPlan.query.get(slot.plan_id)
        user_owner = User.query.get(plan.user_id)
        slot_dict['user_name'] = user_owner.name
        slot_dict['week_start'] = plan.week_start.isoformat()
        slot_dict['applications'] = [app.to_dict() for app in slot.applications]
        result.append(slot_dict)
    
    return jsonify(result), 200

@workouts_bp.route('/slots/<int:slot_id>/apply', methods=['POST'])
@jwt_required()
def coach_apply(slot_id):
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if user.role != 'coach' or not user.coach_profile:
        return jsonify({'error': 'Only coaches can apply'}), 403
    
    slot = PlanSlot.query.get(slot_id)
    if not slot:
        return jsonify({'error': 'Slot not found'}), 404
    
    if not slot.is_published:
        return jsonify({'error': 'Slot is not published'}), 400
    
    if slot.booking_status != 'none':
        return jsonify({'error': 'Slot already booked'}), 400
    
    existing_application = CoachApplication.query.filter_by(
        slot_id=slot_id,
        coach_id=user.coach_profile.id
    ).first()
    
    if existing_application:
        return jsonify({'error': 'You have already applied for this slot'}), 400
    
    data = request.get_json()
    application = CoachApplication(
        slot_id=slot_id,
        coach_id=user.coach_profile.id,
        message=data.get('message')
    )
    
    db.session.add(application)
    db.session.commit()
    
    return jsonify({
        'message': 'Application submitted successfully',
        'application': application.to_dict()
    }), 201

@workouts_bp.route('/slots/<int:slot_id>/applications', methods=['GET'])
@jwt_required()
def get_slot_applications(slot_id):
    user_id = get_jwt_identity()
    slot = PlanSlot.query.get(slot_id)
    
    if not slot:
        return jsonify({'error': 'Slot not found'}), 404
    
    plan = WorkoutPlan.query.get(slot.plan_id)
    if plan.user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    applications = CoachApplication.query.filter_by(
        slot_id=slot_id,
        status='pending'
    ).all()
    
    return jsonify([app.to_dict() for app in applications]), 200

@workouts_bp.route('/applications/<int:app_id>/accept', methods=['POST'])
@jwt_required()
def accept_application(app_id):
    user_id = get_jwt_identity()
    application = CoachApplication.query.get(app_id)
    
    if not application:
        return jsonify({'error': 'Application not found'}), 404
    
    slot = PlanSlot.query.get(application.slot_id)
    plan = WorkoutPlan.query.get(slot.plan_id)
    
    if plan.user_id != user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    application.status = 'accepted'
    slot.coach_id = application.coach_id
    slot.booking_status = 'confirmed'
    slot.is_published = False
    
    CoachApplication.query.filter(
        CoachApplication.slot_id == slot.id,
        CoachApplication.id != app_id
    ).update({'status': 'rejected'})
    
    db.session.commit()
    
    return jsonify({
        'message': 'Application accepted',
        'slot': slot.to_dict()
    }), 200
