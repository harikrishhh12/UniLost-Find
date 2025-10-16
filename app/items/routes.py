"""
Items routes for Campus Lost & Found Portal
"""
from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from datetime import datetime
from app.items import bp
from app.forms import LostItemForm, FoundItemForm, UpdateItemStatusForm, MatchActionForm
from app.models import LostItem, FoundItem, Match, User
from app.utils import save_uploaded_file, delete_uploaded_file, create_matches_for_item
from app import db


@bp.route('/report-lost', methods=['GET', 'POST'])
@login_required
def report_lost():
    """Report a lost item"""
    form = LostItemForm()
    
    if form.validate_on_submit():
        # Handle file upload
        image_filename = None
        if form.image.data:
            image_filename = save_uploaded_file(form.image.data)
            if not image_filename:
                flash('Error uploading image. Please try again.', 'warning')
        
        # Create lost item
        lost_item = LostItem(
            name=form.name.data.strip(),
            description=form.description.data.strip(),
            date_lost=form.date_lost.data,
            location=form.location.data.strip(),
            image_filename=image_filename,
            user_id=current_user.id
        )
        
        try:
            db.session.add(lost_item)
            db.session.commit()
            
            # Create potential matches
            matches_created = create_matches_for_item(lost_item, 'lost')
            
            flash(f'Lost item "{lost_item.name}" reported successfully!', 'success')
            if matches_created > 0:
                flash(f'Found {matches_created} potential match(es)! Check your dashboard.', 'info')
            
            return redirect(url_for('main.dashboard'))
            
        except Exception as e:
            db.session.rollback()
            if image_filename:
                delete_uploaded_file(image_filename)
            flash('Error saving lost item report. Please try again.', 'danger')
    
    return render_template('items/report_lost.html', title='Report Lost Item', form=form)


@bp.route('/report-found', methods=['GET', 'POST'])
@login_required
def report_found():
    """Report a found item"""
    form = FoundItemForm()
    
    if form.validate_on_submit():
        # Handle file upload
        image_filename = None
        if form.image.data:
            image_filename = save_uploaded_file(form.image.data)
            if not image_filename:
                flash('Error uploading image. Please try again.', 'warning')
        
        # Create found item
        found_item = FoundItem(
            name=form.name.data.strip(),
            description=form.description.data.strip(),
            date_found=form.date_found.data,
            location=form.location.data.strip(),
            image_filename=image_filename,
            user_id=current_user.id
        )
        
        try:
            db.session.add(found_item)
            db.session.commit()
            
            # Create potential matches
            matches_created = create_matches_for_item(found_item, 'found')
            
            flash(f'Found item "{found_item.name}" reported successfully!', 'success')
            if matches_created > 0:
                flash(f'Found {matches_created} potential match(es)! Check your dashboard.', 'info')
            
            return redirect(url_for('main.dashboard'))
            
        except Exception as e:
            db.session.rollback()
            if image_filename:
                delete_uploaded_file(image_filename)
            flash('Error saving found item report. Please try again.', 'danger')
    
    return render_template('items/report_found.html', title='Report Found Item', form=form)


@bp.route('/lost/<int:item_id>')
def view_lost_item(item_id):
    """View a specific lost item"""
    lost_item = LostItem.query.get_or_404(item_id)
    matches = lost_item.get_matches()
    
    return render_template('items/view_lost.html', 
                         title=f'Lost: {lost_item.name}', 
                         item=lost_item, 
                         matches=matches)


@bp.route('/found/<int:item_id>')
def view_found_item(item_id):
    """View a specific found item"""
    found_item = FoundItem.query.get_or_404(item_id)
    matches = found_item.get_matches()
    
    return render_template('items/view_found.html', 
                         title=f'Found: {found_item.name}', 
                         item=found_item, 
                         matches=matches)


@bp.route('/update-lost-status/<int:item_id>', methods=['GET', 'POST'])
@login_required
def update_lost_status(item_id):
    """Update lost item status"""
    lost_item = LostItem.query.get_or_404(item_id)
    
    # Check ownership
    if lost_item.user_id != current_user.id:
        flash('You can only update your own reports.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    form = UpdateItemStatusForm()
    if form.validate_on_submit():
        lost_item.status = form.status.data
        lost_item.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
            flash(f'Status updated for "{lost_item.name}".', 'success')
            
        except Exception as e:
            db.session.rollback()
            flash('Error updating status. Please try again.', 'danger')
        
        return redirect(url_for('main.dashboard'))
    
    # Pre-populate form with current status
    form.status.data = lost_item.status
    
    return render_template('items/update_status.html', 
                         title='Update Status', 
                         form=form, 
                         item=lost_item, 
                         item_type='lost')


@bp.route('/update-found-status/<int:item_id>', methods=['GET', 'POST'])
@login_required
def update_found_status(item_id):
    """Update found item status"""
    found_item = FoundItem.query.get_or_404(item_id)
    
    # Check ownership
    if found_item.user_id != current_user.id:
        flash('You can only update your own reports.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    form = UpdateItemStatusForm()
    form.status.choices = [
        ('available', 'Still Available'),
        ('claimed', 'Claimed by Owner'),
        ('returned', 'Returned to Owner')
    ]
    
    if form.validate_on_submit():
        found_item.status = form.status.data
        found_item.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
            flash(f'Status updated for "{found_item.name}".', 'success')
            
        except Exception as e:
            db.session.rollback()
            flash('Error updating status. Please try again.', 'danger')
        
        return redirect(url_for('main.dashboard'))
    
    # Pre-populate form with current status
    form.status.data = found_item.status
    
    return render_template('items/update_status.html', 
                         title='Update Status', 
                         form=form, 
                         item=found_item, 
                         item_type='found')


@bp.route('/match/<int:match_id>/action', methods=['GET', 'POST'])
@login_required
def match_action(match_id):
    """Handle match actions (confirm/reject)"""
    match = Match.query.get_or_404(match_id)
    
    # Check if user is involved in this match
    lost_reporter = match.get_lost_reporter()
    found_reporter = match.get_found_reporter()
    
    if current_user.id not in [lost_reporter.id, found_reporter.id]:
        flash('You can only manage matches for your own items.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    form = MatchActionForm()
    if form.validate_on_submit():
        match.status = form.action.data
        match.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
            
            if form.action.data == 'confirmed':
                flash('Match confirmed! Please coordinate with the other user.', 'success')
            else:
                flash('Match marked as not matching.', 'info')
                
        except Exception as e:
            db.session.rollback()
            flash('Error updating match. Please try again.', 'danger')
        
        return redirect(url_for('main.dashboard'))
    
    return render_template('items/match_action.html', 
                         title='Match Action', 
                         form=form, 
                         match=match,
                         lost_reporter=lost_reporter,
                         found_reporter=found_reporter)


@bp.route('/delete-lost/<int:item_id>', methods=['POST'])
@login_required
def delete_lost_item(item_id):
    """Delete a lost item (POST only for security)"""
    lost_item = LostItem.query.get_or_404(item_id)
    
    # Check ownership
    if lost_item.user_id != current_user.id:
        flash('You can only delete your own reports.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    try:
        # Delete associated image if exists
        if lost_item.image_filename:
            delete_uploaded_file(lost_item.image_filename)
        
        # Delete item (cascading will delete matches)
        db.session.delete(lost_item)
        db.session.commit()
        
        flash(f'Lost item report "{lost_item.name}" deleted successfully.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error deleting item report. Please try again.', 'danger')
    
    return redirect(url_for('main.dashboard'))


@bp.route('/delete-found/<int:item_id>', methods=['POST'])
@login_required
def delete_found_item(item_id):
    """Delete a found item (POST only for security)"""
    found_item = FoundItem.query.get_or_404(item_id)
    
    # Check ownership
    if found_item.user_id != current_user.id:
        flash('You can only delete your own reports.', 'danger')
        return redirect(url_for('main.dashboard'))
    
    try:
        # Delete associated image if exists
        if found_item.image_filename:
            delete_uploaded_file(found_item.image_filename)
        
        # Delete item (cascading will delete matches)
        db.session.delete(found_item)
        db.session.commit()
        
        flash(f'Found item report "{found_item.name}" deleted successfully.', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash('Error deleting item report. Please try again.', 'danger')
    
    return redirect(url_for('main.dashboard'))