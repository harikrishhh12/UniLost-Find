"""
Authentication blueprint for Campus Lost & Found Portal
"""
from flask import Blueprint

bp = Blueprint('auth', __name__)

from app.auth import routes