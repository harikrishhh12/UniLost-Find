"""
Main blueprint for Campus Lost & Found Portal
"""
from flask import Blueprint

bp = Blueprint('main', __name__)

from app.main import routes