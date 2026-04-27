from datetime import datetime
from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    coach_profile = db.relationship('CoachProfile', backref='user', uselist=False, lazy=True)
    workout_plans = db.relationship('WorkoutPlan', backref='user', lazy=True)
    ratings_given = db.relationship('Rating', backref='rater', lazy=True)
    bookings = db.relationship('Booking', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'name': self.name,
            'email': self.email,
            'phone': self.phone
        }

class CoachProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    expertise = db.Column(db.Text, nullable=False)
    bio = db.Column(db.Text, nullable=True)
    experience_years = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    ratings = db.relationship('Rating', backref='coach', lazy=True)
    applications = db.relationship('CoachApplication', backref='coach', lazy=True)
    slots = db.relationship('PlanSlot', backref='coach', lazy=True)
    bookings = db.relationship('Booking', backref='coach', lazy=True)
    
    def average_rating(self):
        if not self.ratings:
            return 0
        total = sum(r.score for r in self.ratings)
        return round(total / len(self.ratings), 1)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.user.name,
            'expertise': self.expertise,
            'bio': self.bio,
            'experience_years': self.experience_years,
            'average_rating': self.average_rating(),
            'rating_count': len(self.ratings)
        }

class WorkoutCategory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    items = db.relationship('WorkoutItem', backref='category', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description
        }

class WorkoutItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('workout_category.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'category_id': self.category_id,
            'category_name': self.category.name,
            'name': self.name,
            'description': self.description
        }

class WorkoutPlan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    week_start = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), default='draft')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    slots = db.relationship('PlanSlot', backref='plan', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'week_start': self.week_start.isoformat(),
            'status': self.status
        }

class PlanSlot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey('workout_plan.id'), nullable=False)
    day_of_week = db.Column(db.Integer, nullable=False)
    time_slot = db.Column(db.String(20), nullable=False)
    workout_item_id = db.Column(db.Integer, db.ForeignKey('workout_item.id'), nullable=True)
    workout_item_name = db.Column(db.String(100), nullable=True)
    category_name = db.Column(db.String(50), nullable=True)
    duration_minutes = db.Column(db.Integer, default=60)
    notes = db.Column(db.Text, nullable=True)
    coach_id = db.Column(db.Integer, db.ForeignKey('coach_profile.id'), nullable=True)
    booking_status = db.Column(db.String(20), default='none')
    is_published = db.Column(db.Boolean, default=False)
    
    booking = db.relationship('Booking', backref='slot', uselist=False, lazy=True)
    applications = db.relationship('CoachApplication', backref='slot', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'plan_id': self.plan_id,
            'day_of_week': self.day_of_week,
            'time_slot': self.time_slot,
            'workout_item_id': self.workout_item_id,
            'workout_item_name': self.workout_item_name,
            'category_name': self.category_name,
            'duration_minutes': self.duration_minutes,
            'notes': self.notes,
            'coach_id': self.coach_id,
            'coach_name': self.coach.user.name if self.coach else None,
            'booking_status': self.booking_status,
            'is_published': self.is_published
        }

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    slot_id = db.Column(db.Integer, db.ForeignKey('plan_slot.id'), nullable=False)
    coach_id = db.Column(db.Integer, db.ForeignKey('coach_profile.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')
    booked_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    rating = db.relationship('Rating', backref='booking', uselist=False, lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'slot_id': self.slot_id,
            'coach_id': self.coach_id,
            'coach_name': self.coach.user.name if self.coach else None,
            'user_id': self.user_id,
            'user_name': self.user.name if self.user else None,
            'status': self.status,
            'booked_at': self.booked_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'has_rating': self.rating is not None
        }

class CoachApplication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    slot_id = db.Column(db.Integer, db.ForeignKey('plan_slot.id'), nullable=False)
    coach_id = db.Column(db.Integer, db.ForeignKey('coach_profile.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')
    message = db.Column(db.Text, nullable=True)
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'slot_id': self.slot_id,
            'coach_id': self.coach_id,
            'coach_name': self.coach.user.name if self.coach else None,
            'coach_expertise': self.coach.expertise if self.coach else None,
            'status': self.status,
            'message': self.message,
            'applied_at': self.applied_at.isoformat()
        }

class Rating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('booking.id'), nullable=False)
    coach_id = db.Column(db.Integer, db.ForeignKey('coach_profile.id'), nullable=False)
    rater_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'booking_id': self.booking_id,
            'coach_id': self.coach_id,
            'coach_name': self.coach.user.name if self.coach else None,
            'rater_id': self.rater_id,
            'rater_name': self.rater.name if self.rater else None,
            'score': self.score,
            'comment': self.comment,
            'created_at': self.created_at.isoformat()
        }
