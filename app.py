import os
from flask import Flask
from models import db
from routes import main
from dotenv import load_dotenv

# Load .env file for local development
load_dotenv()

def create_app():
    app = Flask(__name__)

    # ── Configuration ──────────────────────────────────
    app.config['SECRET_KEY']                  = os.environ.get('SECRET_KEY', 'fallback-secret')
    app.config['SQLALCHEMY_DATABASE_URI']     = os.environ.get('DATABASE_URL', 'sqlite:///local.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Fix for Railway's postgres:// URL format (SQLAlchemy needs postgresql://)
    db_url = app.config['SQLALCHEMY_DATABASE_URI']
    if db_url.startswith("postgres://"):
        app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace("postgres://", "postgresql://", 1)

    # ── Initialize extensions ──────────────────────────
    db.init_app(app)

    # ── Register routes ────────────────────────────────
    app.register_blueprint(main)

    # ── Create tables if they don't exist ──────────────
    with app.app_context():
        db.create_all()
        seed_data()  # Add sample data on first run

    return app


def seed_data():
    """Add sample items to the database if empty."""
    from models import Item
    if Item.query.count() == 0:
        sample_items = [
            Item(name="Laptop",       description="Dell XPS 15 laptop",       quantity=5),
            Item(name="Mouse",        description="Wireless optical mouse",    quantity=20),
            Item(name="Keyboard",     description="Mechanical USB keyboard",   quantity=15),
            Item(name="Monitor",      description="27-inch 4K display",        quantity=8),
            Item(name="Headphones",   description="Noise-cancelling headset",  quantity=10),
        ]
        db.session.add_all(sample_items)
        db.session.commit()
        print("✅ Sample data seeded successfully.")


# This runs when you do: python app.py
if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)