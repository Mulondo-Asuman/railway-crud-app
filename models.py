from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Item(db.Model):
    __tablename__ = 'items'

    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300), nullable=True)
    quantity    = db.Column(db.Integer, default=1)
    created_at  = db.Column(db.DateTime, server_default=db.func.now())

    def to_dict(self):
        return {
            "id":          self.id,
            "name":        self.name,
            "description": self.description,
            "quantity":    self.quantity,
            "created_at":  str(self.created_at)
        }