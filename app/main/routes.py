"""
Main routes for Campus Lost & Found Portal
"""
from flask import render_template, request, redirect, url_for, current_app
from flask_login import login_required, current_user
from sqlalchemy import desc, or_, and_
from app.main import bp
from app.models import LostItem, FoundItem, Match, User
from app import db


@bp.route('/')
def index():
    """Home page"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    # Get recent lost and found items for display
    recent_lost = LostItem.query.filter_by(status='active').order_by(desc(LostItem.created_at)).limit(6).all()
    recent_found = FoundItem.query.filter_by(status='available').order_by(desc(FoundItem.created_at)).limit(6).all()
    
    # Get statistics
    stats = {
        'total_lost': LostItem.query.filter_by(status='active').count(),
        'total_found': FoundItem.query.filter_by(status='available').count(),
        'total_matches': Match.query.filter_by(status='confirmed').count(),
        'total_users': User.query.count()
    }
    
    return render_template('main/index.html', 
                         title='Campus Lost & Found Portal',
                         recent_lost=recent_lost,
                         recent_found=recent_found,
                         stats=stats)


@bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    # Get user's items
    lost_items = current_user.lost_items.order_by(desc(LostItem.created_at)).all()
    found_items = current_user.found_items.order_by(desc(FoundItem.created_at)).all()
    
    # Get user's matches
    matches = current_user.get_matches()
    
    # Separate new/pending matches from others
    new_matches = [m for m in matches if m.status == 'pending']
    confirmed_matches = [m for m in matches if m.status == 'confirmed']
    rejected_matches = [m for m in matches if m.status == 'rejected']
    
    return render_template('main/dashboard.html', 
                         title='My Dashboard',
                         lost_items=lost_items,
                         found_items=found_items,
                         new_matches=new_matches,
                         confirmed_matches=confirmed_matches,
                         rejected_matches=rejected_matches)


@bp.route('/browse')
def browse():
    """Browse all lost and found items"""
    page = request.args.get('page', 1, type=int)
    item_type = request.args.get('type', 'all')  # all, lost, found
    search = request.args.get('search', '')
    
    per_page = current_app.config.get('POSTS_PER_PAGE', 10)
    
    # Build queries
    lost_query = LostItem.query.filter_by(status='active')
    found_query = FoundItem.query.filter_by(status='available')
    
    # Apply search filter
    if search:
        search_term = f'%{search}%'
        lost_query = lost_query.filter(
            or_(
                LostItem.name.contains(search_term),
                LostItem.description.contains(search_term),
                LostItem.location.contains(search_term)
            )
        )
        found_query = found_query.filter(
            or_(
                FoundItem.name.contains(search_term),
                FoundItem.description.contains(search_term),
                FoundItem.location.contains(search_term)
            )
        )
    
    # Get items based on type filter
    if item_type == 'lost':
        items = lost_query.order_by(desc(LostItem.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )
        items.item_type = 'lost'
    elif item_type == 'found':
        items = found_query.order_by(desc(FoundItem.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )
        items.item_type = 'found'
    else:  # all
        # For 'all', we'll alternate between lost and found items
        lost_items = lost_query.order_by(desc(LostItem.created_at)).all()
        found_items = found_query.order_by(desc(FoundItem.created_at)).all()
        
        # Combine and sort by creation date
        all_items = []
        for item in lost_items:
            all_items.append(('lost', item))
        for item in found_items:
            all_items.append(('found', item))
        
        # Sort by creation date (newest first)
        all_items.sort(key=lambda x: x[1].created_at, reverse=True)
        
        # Simple pagination
        start = (page - 1) * per_page
        end = start + per_page
        paginated_items = all_items[start:end]
        
        # Create mock pagination object
        class MockPagination:
            def __init__(self, items, page, per_page, total):
                self.items = items
                self.page = page
                self.per_page = per_page
                self.total = total
                self.pages = (total + per_page - 1) // per_page
                self.has_prev = page > 1
                self.has_next = page < self.pages
                self.prev_num = page - 1 if self.has_prev else None
                self.next_num = page + 1 if self.has_next else None
                self.item_type = 'all'
            
            def iter_pages(self):
                for num in range(max(1, self.page - 2), min(self.pages + 1, self.page + 3)):
                    yield num
        
        items = MockPagination(paginated_items, page, per_page, len(all_items))
    
    return render_template('main/browse.html', 
                         title='Browse Items',
                         items=items,
                         item_type=item_type,
                         search=search)


@bp.route('/search')
def search():
    """Search for lost and found items"""
    query = request.args.get('q', '')
    
    if not query:
        return redirect(url_for('main.browse'))
    
    return redirect(url_for('main.browse', search=query))


@bp.route('/about')
def about():
    """About page"""
    return render_template('main/about.html', title='About')


@bp.route('/contact')
def contact():
    """Contact page"""
    return render_template('main/contact.html', title='Contact Us')


@bp.route('/help')
def help():
    """Help page"""
    return render_template('main/help.html', title='Help & FAQ')