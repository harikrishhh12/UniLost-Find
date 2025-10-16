#!/usr/bin/env python3
"""
Campus Lost & Found Portal - Main Application Entry Point
"""
import os
from flask.cli import with_appcontext
import click
from app import create_app, db
from app.models import User, LostItem, FoundItem, Match

# Create Flask application instance
app = create_app(os.getenv('FLASK_CONFIG') or 'default')


@app.shell_context_processor
def make_shell_context():
    """Make database models available in Flask shell"""
    return {
        'db': db,
        'User': User,
        'LostItem': LostItem,
        'FoundItem': FoundItem,
        'Match': Match
    }


@app.cli.command()
@click.option('--drop-first', is_flag=True, help='Drop all tables before creating')
def init_db(drop_first):
    """Initialize the database"""
    if drop_first:
        db.drop_all()
        click.echo('Dropped all database tables.')
    
    db.create_all()
    click.echo('Initialized the database.')


@app.cli.command()
def create_sample_data():
    """Create sample data for testing"""
    from werkzeug.security import generate_password_hash
    from datetime import datetime, timedelta
    
    # Create sample users
    user1 = User(
        name='John Doe',
        email='john@university.edu',
        password_hash=generate_password_hash('password123')
    )
    
    user2 = User(
        name='Jane Smith',
        email='jane@university.edu',
        password_hash=generate_password_hash('password123')
    )
    
    db.session.add(user1)
    db.session.add(user2)
    db.session.commit()
    
    # Create sample lost items
    lost_item1 = LostItem(
        name='Blue Backpack',
        description='Navy blue Jansport backpack with laptop inside',
        date_lost=datetime.now() - timedelta(days=2),
        location='Library 2nd Floor',
        user_id=user1.id
    )
    
    lost_item2 = LostItem(
        name='iPhone 13',
        description='Black iPhone 13 with cracked screen protector',
        date_lost=datetime.now() - timedelta(days=1),
        location='Student Center Cafeteria',
        user_id=user1.id
    )
    
    db.session.add(lost_item1)
    db.session.add(lost_item2)
    
    # Create sample found items
    found_item1 = FoundItem(
        name='Blue Backpack',
        description='Navy blue backpack found in library',
        date_found=datetime.now() - timedelta(days=1),
        location='Library Information Desk',
        user_id=user2.id
    )
    
    db.session.add(found_item1)
    db.session.commit()
    
    click.echo('Created sample data successfully!')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)