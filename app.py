import os
from flask import Flask
from models import db
from routes import main
from dotenv import load_dotenv

load_dotenv()

def create_app():
    app = Flask(__name__)

    # ── Get and fix DATABASE_URL ──────────────────────
    db_url = os.environ.get('DATABASE_URL', '')

    if not db_url:
        print("ERROR: DATABASE_URL is not set!")
        raise RuntimeError("DATABASE_URL is not set")

    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)

    print(f"DATABASE_URL found: {db_url[:30]}...")  # prints first 30 chars only

    # ── App config ────────────────────────────────────
    app.config['SECRET_KEY']                     = os.environ.get('SECRET_KEY', 'dev-secret-123')
    app.config['SQLALCHEMY_DATABASE_URI']        = db_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS']      = {
        "pool_pre_ping": True,
        "pool_recycle":  300,
    }

    # ── Initialize ────────────────────────────────────
    db.init_app(app)
    app.register_blueprint(main)

    # ── Create tables ─────────────────────────────────
    with app.app_context():
        try:
            db.create_all()
            print("SUCCESS: Tables created/verified in PostgreSQL")
            seed_data()
        except Exception as e:
            print(f"FAILED: Database setup error: {e}")
            raise e

    return app


def seed_data():
    from models import Item
    try:
        count = Item.query.count()
        print(f"Current items in database: {count}")
        if count == 0:
            sample_items = [
                Item(name="Laptop",     description="Dell XPS 15 laptop",      quantity=5),
                Item(name="Mouse",      description="Wireless optical mouse",   quantity=20),
                Item(name="Keyboard",   description="Mechanical USB keyboard",  quantity=15),
                Item(name="Monitor",    description="27-inch 4K display",       quantity=8),
                Item(name="Headphones", description="Noise-cancelling headset", quantity=10),
            ]
            db.session.add_all(sample_items)
            db.session.commit()
            print("SUCCESS: Sample data seeded")
        else:
            print(f"Skipping seed — {count} items already exist")
    except Exception as e:
        db.session.rollback()
        print(f"FAILED: Seeding error: {e}")


# Create app at module level
app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)