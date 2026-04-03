from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Item(db.Model):
    """
    Represents an item in our inventory system.
    This creates a table called 'item' in the database.
    """
    __tablename__ = 'items'

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300), nullable=True)
    quantity    = db.Column(db.Integer, default=1)
    created_at  = db.Column(db.DateTime, server_default=db.func.now())

    def to_dict(self):
        """Convert item to dictionary for JSON responses."""
        return {
            "id":          self.id,
            "name":        self.name,
            "description": self.description,
            "quantity":    self.quantity,
            "created_at":  str(self.created_at)
        }

    def __repr__(self):
        return f"<Item {self.id}: {self.name}>"