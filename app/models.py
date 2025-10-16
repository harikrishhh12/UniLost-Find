"""
Database models for Campus Lost & Found Portal
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID for Flask-Login"""
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    """User model for authentication and user management"""
    
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    lost_items = db.relationship('LostItem', backref='reporter', lazy='dynamic', cascade='all, delete-orphan')
    found_items = db.relationship('FoundItem', backref='finder', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.email}>'
    
    def set_password(self, password):
        """Set password hash"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash"""
        return check_password_hash(self.password_hash, password)
    
    def get_matches(self):
        """Get all matches related to this user's items"""
        lost_matches = db.session.query(Match).join(LostItem).filter(LostItem.user_id == self.id).all()
        found_matches = db.session.query(Match).join(FoundItem).filter(FoundItem.user_id == self.id).all()
        
        # Combine and deduplicate matches
        all_matches = list(set(lost_matches + found_matches))
        return sorted(all_matches, key=lambda x: x.created_at, reverse=True)


class LostItem(db.Model):
    """Model for lost item reports"""
    
    __tablename__ = 'lost_items'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date_lost = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    image_filename = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(20), default='active')  # active, found, closed
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    matches = db.relationship('Match', foreign_keys='Match.lost_item_id', backref='lost_item', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<LostItem {self.name}>'
    
    def get_matches(self):
        """Get all matches for this lost item"""
        return Match.query.filter_by(lost_item_id=self.id).order_by(Match.created_at.desc()).all()


class FoundItem(db.Model):
    """Model for found item reports"""
    
    __tablename__ = 'found_items'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date_found = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    image_filename = db.Column(db.String(200), nullable=True)
    status = db.Column(db.String(20), default='available')  # available, claimed, returned
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    matches = db.relationship('Match', foreign_keys='Match.found_item_id', backref='found_item', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<FoundItem {self.name}>'
    
    def get_matches(self):
        """Get all matches for this found item"""
        return Match.query.filter_by(found_item_id=self.id).order_by(Match.created_at.desc()).all()


class Match(db.Model):
    """Model for matching lost and found items"""
    
    __tablename__ = 'matches'
    
    id = db.Column(db.Integer, primary_key=True)
    lost_item_id = db.Column(db.Integer, db.ForeignKey('lost_items.id'), nullable=False)
    found_item_id = db.Column(db.Integer, db.ForeignKey('found_items.id'), nullable=False)
    similarity_score = db.Column(db.Float, default=0.0)  # Matching confidence score
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Ensure unique constraint
    __table_args__ = (db.UniqueConstraint('lost_item_id', 'found_item_id', name='unique_match'),)
    
    def __repr__(self):
        return f'<Match L{self.lost_item_id}-F{self.found_item_id}>'
    
    def get_lost_reporter(self):
        """Get the user who reported the lost item"""
        return User.query.join(LostItem).filter(LostItem.id == self.lost_item_id).first()
    
    def get_found_reporter(self):
        """Get the user who reported the found item"""
        return User.query.join(FoundItem).filter(FoundItem.id == self.found_item_id).first()