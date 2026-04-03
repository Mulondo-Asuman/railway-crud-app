from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from models import db, Item

main = Blueprint('main', __name__)


# ─────────────────────────────────────────────
# WEB PAGE ROUTES
# ─────────────────────────────────────────────

@main.route('/')
def index():
    count = Item.query.count()
    return render_template('index.html', count=count)


@main.route('/items')
def list_items():
    items = Item.query.order_by(Item.created_at.desc()).all()
    return render_template('items.html', items=items)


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


@main.route('/items/edit/<int:item_id>', methods=['GET', 'POST'])
def edit_item(item_id):
    item = Item.query.get_or_404(item_id)

    if request.method == 'POST':
        item.name        = request.form.get('name', item.name)
        item.description = request.form.get('description', item.description)
        item.quantity    = int(request.form.get('quantity', item.quantity))

        try:
            db.session.commit()
            flash(f'Item "{item.name}" updated!', 'success')
            return redirect(url_for('main.list_items'))
        except Exception as e:
            db.session.rollback()
            flash(f'Update error: {str(e)}', 'error')

    return render_template('add_item.html', item=item)


@main.route('/items/delete/<int:item_id>', methods=['POST'])
def delete_item(item_id):
    item = Item.query.get_or_404(item_id)
    try:
        name = item.name
        db.session.delete(item)
        db.session.commit()
        flash(f'Item "{name}" deleted.', 'info')
    except Exception as e:
        db.session.rollback()
        flash(f'Delete error: {str(e)}', 'error')
    return redirect(url_for('main.list_items'))


# ─────────────────────────────────────────────
# API ROUTES
# ─────────────────────────────────────────────

@main.route('/api/items', methods=['GET'])
def api_get_items():
    items = Item.query.all()
    return jsonify({
        "status": "success",
        "count":  len(items),
        "items":  [i.to_dict() for i in items]
    })


@main.route('/api/items/<int:item_id>', methods=['GET'])
def api_get_item(item_id):
    item = Item.query.get_or_404(item_id)
    return jsonify({"status": "success", "item": item.to_dict()})


@main.route('/api/items', methods=['POST'])
def api_create_item():
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({"status": "error", "message": "Name is required"}), 400
    try:
        item = Item(
            name=data['name'],
            description=data.get('description', ''),
            quantity=data.get('quantity', 1)
        )
        db.session.add(item)
        db.session.commit()
        return jsonify({"status": "success", "item": item.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500


@main.route('/api/items/<int:item_id>', methods=['PUT'])
def api_update_item(item_id):
    item = Item.query.get_or_404(item_id)
    data = request.get_json()
    try:
        item.name        = data.get('name', item.name)
        item.description = data.get('description', item.description)
        item.quantity    = data.get('quantity', item.quantity)
        db.session.commit()
        return jsonify({"status": "success", "item": item.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500


@main.route('/api/items/<int:item_id>', methods=['DELETE'])
def api_delete_item(item_id):
    item = Item.query.get_or_404(item_id)
    try:
        db.session.delete(item)
        db.session.commit()
        return jsonify({"status": "success", "message": f"Item {item_id} deleted"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500


# ─────────────────────────────────────────────
# HEALTH CHECK
# ─────────────────────────────────────────────

@main.route('/health')
def health():
    try:
        Item.query.count()
        return jsonify({"status": "healthy", "database": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500