"""
Utility functions for Campus Lost & Found Portal
"""
import os
import uuid
import re
from PIL import Image
from flask import current_app
from werkzeug.utils import secure_filename
from difflib import SequenceMatcher
from app.models import LostItem, FoundItem, Match
from app import db


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


def save_uploaded_file(file):
    """
    Save uploaded file with unique filename
    
    Args:
        file: FileStorage object from form
        
    Returns:
        str: Filename if successful, None if failed
    """
    if file and allowed_file(file.filename):
        # Create unique filename
        filename = secure_filename(file.filename)
        name, ext = os.path.splitext(filename)
        unique_filename = f"{uuid.uuid4().hex}{ext}"
        
        # Save file
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        
        try:
            # Resize image to reduce file size
            image = Image.open(file)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Resize image (max 800x600 pixels)
            max_size = (800, 600)
            image.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Save optimized image
            image.save(filepath, 'JPEG', quality=85, optimize=True)
            
            return unique_filename
            
        except Exception as e:
            print(f"Error saving file: {e}")
            return None
    
    return None


def delete_uploaded_file(filename):
    """Delete uploaded file"""
    if filename:
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        try:
            if os.path.exists(filepath):
                os.remove(filepath)
                return True
        except Exception as e:
            print(f"Error deleting file: {e}")
    
    return False


def normalize_text(text):
    """
    Normalize text for better matching
    
    Args:
        text (str): Input text
        
    Returns:
        str: Normalized text
    """
    if not text:
        return ""
    
    # Convert to lowercase
    text = text.lower()
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Remove special characters except spaces and alphanumeric
    text = re.sub(r'[^a-z0-9\s]', '', text)
    
    return text


def calculate_similarity(text1, text2):
    """
    Calculate similarity between two texts
    
    Args:
        text1 (str): First text
        text2 (str): Second text
        
    Returns:
        float: Similarity score (0.0 to 1.0)
    """
    if not text1 or not text2:
        return 0.0
    
    # Normalize texts
    norm_text1 = normalize_text(text1)
    norm_text2 = normalize_text(text2)
    
    # Calculate sequence similarity
    similarity = SequenceMatcher(None, norm_text1, norm_text2).ratio()
    
    # Check for common keywords
    words1 = set(norm_text1.split())
    words2 = set(norm_text2.split())
    
    if words1 and words2:
        # Calculate word overlap
        common_words = words1.intersection(words2)
        word_overlap = len(common_words) / max(len(words1), len(words2))
        
        # Combine similarities (weighted average)
        combined_similarity = (similarity * 0.7) + (word_overlap * 0.3)
        return min(combined_similarity, 1.0)
    
    return similarity


def find_potential_matches(item, item_type='lost'):
    """
    Find potential matches for a lost or found item
    
    Args:
        item: LostItem or FoundItem instance
        item_type (str): 'lost' or 'found'
        
    Returns:
        list: List of potential matches with similarity scores
    """
    matches = []
    
    if item_type == 'lost':
        # Find matching found items
        found_items = FoundItem.query.filter_by(status='available').all()
        
        for found_item in found_items:
            # Skip if users are the same
            if found_item.user_id == item.user_id:
                continue
            
            # Check if match already exists
            existing_match = Match.query.filter_by(
                lost_item_id=item.id,
                found_item_id=found_item.id
            ).first()
            
            if existing_match:
                continue
            
            # Calculate similarity
            name_similarity = calculate_similarity(item.name, found_item.name)
            desc_similarity = calculate_similarity(item.description, found_item.description)
            
            # Combined similarity (weighted average)
            overall_similarity = (name_similarity * 0.6) + (desc_similarity * 0.4)
            
            # Only consider matches above threshold
            if overall_similarity >= 0.3:  # 30% similarity threshold
                matches.append({
                    'item': found_item,
                    'similarity': overall_similarity,
                    'name_similarity': name_similarity,
                    'desc_similarity': desc_similarity
                })
    
    elif item_type == 'found':
        # Find matching lost items
        lost_items = LostItem.query.filter_by(status='active').all()
        
        for lost_item in lost_items:
            # Skip if users are the same
            if lost_item.user_id == item.user_id:
                continue
            
            # Check if match already exists
            existing_match = Match.query.filter_by(
                lost_item_id=lost_item.id,
                found_item_id=item.id
            ).first()
            
            if existing_match:
                continue
            
            # Calculate similarity
            name_similarity = calculate_similarity(lost_item.name, item.name)
            desc_similarity = calculate_similarity(lost_item.description, item.description)
            
            # Combined similarity (weighted average)
            overall_similarity = (name_similarity * 0.6) + (desc_similarity * 0.4)
            
            # Only consider matches above threshold
            if overall_similarity >= 0.3:  # 30% similarity threshold
                matches.append({
                    'item': lost_item,
                    'similarity': overall_similarity,
                    'name_similarity': name_similarity,
                    'desc_similarity': desc_similarity
                })
    
    # Sort by similarity score (highest first)
    matches.sort(key=lambda x: x['similarity'], reverse=True)
    
    return matches


def create_matches_for_item(item, item_type='lost'):
    """
    Create database matches for a new item
    
    Args:
        item: LostItem or FoundItem instance
        item_type (str): 'lost' or 'found'
        
    Returns:
        int: Number of matches created
    """
    potential_matches = find_potential_matches(item, item_type)
    matches_created = 0
    
    for match_data in potential_matches[:5]:  # Limit to top 5 matches
        try:
            if item_type == 'lost':
                match = Match(
                    lost_item_id=item.id,
                    found_item_id=match_data['item'].id,
                    similarity_score=match_data['similarity']
                )
            else:  # found
                match = Match(
                    lost_item_id=match_data['item'].id,
                    found_item_id=item.id,
                    similarity_score=match_data['similarity']
                )
            
            db.session.add(match)
            matches_created += 1
            
        except Exception as e:
            print(f"Error creating match: {e}")
    
    try:
        db.session.commit()
        return matches_created
    except Exception as e:
        db.session.rollback()
        print(f"Error committing matches: {e}")
        return 0