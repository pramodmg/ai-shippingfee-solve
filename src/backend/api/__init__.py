"""
API module for shipping fee calculator
"""

from flask import Flask

__all__ = ['create_app']


def create_app():
    """Create and configure Flask app"""
    from .app import app
    return app
