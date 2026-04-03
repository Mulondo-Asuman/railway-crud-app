from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from models import db, Item

# Blueprint groups all routes together
main = Blueprint('main', __name__)


# ─────────────────────────────────────────────
# WEB PAGE ROUTES (for browser)
# ─────────────────────────────────────────────

@main.route('/')
def index():
    """Homepage — shows welcome message and item count."""
    count = Item.query.count()
    return render_template('index.html', count=count)


@main.route('/items')
def list_items():
    """Show all items in the database."""
    items = Item.query.order_by(Item.created_at.desc()).all()
    return render_template('items.html', items=items)


@main.route('/items/add', methods=['GET', 'POST'])
def add_item():
    """Show form to add item (GET) or save new item (POST)."""
    if request.method == 'POST':
        name        = request.form.get('name')
        description = request.form.get('description')
        quantity    = request.form.get('quantity', 1)

        if not name:
            flash('Name is required!', 'error')
            return redirect(url_for('main.add_item'))

        new_item = Item(name=name, description=description, quantity=int(quantity))
        db.session.add(new_item)
        db.session.commit()
        flash(f'Item "{name}" added successfully!', 'success')
        return redirect(url_for('main.list_items'))

    return render_template('add_item.html')


@main.route('/items/add', methods=['GET', 'POST'])
def add_item():
    if request.method == 'POST':
        name        = request.form.get('name')
        description = request.form.get('description')
        quantity    = request.form.get('quantity', 1)

        if not name:
            flash('Name is required!', 'error')
            return redirect(url_for('main.add_item'))

        try:
            new_item = Item(
                name=name,
                description=description,
                quantity=int(quantity)
            )
            db.session.add(new_item)
            db.session.commit()
            flash(f'Item "{name}" added successfully!', 'success')
            return redirect(url_for('main.list_items'))

        except Exception as e:
            db.session.rollback()
            flash(f'Database error: {str(e)}', 'error')
            return redirect(url_for('main.add_item'))

    return render_template('add_item.html')


@main.route('/items/delete/<int:item_id>', methods=['POST'])
def delete_item(item_id):
    """Delete an item from the database."""
    item = Item.query.get_or_404(item_id)
    name = item.name
    db.session.delete(item)
    db.session.commit()
    flash(f'Item "{name}" deleted.', 'info')
    return redirect(url_for('main.list_items'))


# ─────────────────────────────────────────────
# API ROUTES (for JSON — shows advanced skill)
# ─────────────────────────────────────────────

@main.route('/api/items', methods=['GET'])
def api_get_items():
    """API: Return all items as JSON."""
    items = Item.query.all()
    return jsonify({
        "status":  "success",
        "count":   len(items),
        "items":   [i.to_dict() for i in items]
    })


@main.route('/api/items/<int:item_id>', methods=['GET'])
def api_get_item(item_id):
    """API: Return one item as JSON."""
    item = Item.query.get_or_404(item_id)
    return jsonify({"status": "success", "item": item.to_dict()})


@main.route('/api/items', methods=['POST'])
def api_create_item():
    """API: Create item from JSON body."""
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({"status": "error", "message": "Name is required"}), 400

    item = Item(
        name=data['name'],
        description=data.get('description', ''),
        quantity=data.get('quantity', 1)
    )
    db.session.add(item)
    db.session.commit()
    return jsonify({"status": "success", "item": item.to_dict()}), 201


@main.route('/api/items/<int:item_id>', methods=['PUT'])
def api_update_item(item_id):
    """API: Update item from JSON body."""
    item = Item.query.get_or_404(item_id)
    data = request.get_json()
    item.name        = data.get('name', item.name)
    item.description = data.get('description', item.description)
    item.quantity    = data.get('quantity', item.quantity)
    db.session.commit()
    return jsonify({"status": "success", "item": item.to_dict()})


@main.route('/api/items/<int:item_id>', methods=['DELETE'])
def api_delete_item(item_id):
    """API: Delete an item."""
    item = Item.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({"status": "success", "message": f"Item {item_id} deleted"})


# ─────────────────────────────────────────────
# HEALTH CHECK (Railway uses this to verify app)
# ─────────────────────────────────────────────

@main.route('/health')
def health():
    """Health check endpoint for Railway monitoring."""
    try:
        Item.query.count()  # test DB connection
        return jsonify({"status": "healthy", "database": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500