from __future__ import annotations

from typing import Any

from flask import Blueprint, current_app, redirect, render_template, request, session, url_for, jsonify

from .db import (
    active_vendors,
    fetch_all,
    get_db,
    get_invoice,
    get_invoice_items,
    invoice_list,
    invoice_number_exists,
    invoice_summary_counts,
    next_confirmation_id,
    user_by_username,
    vendor_by_id,
)

bp = Blueprint('main', __name__)


def current_user() -> Any | None:
    username = session.get('username')
    if not username:
        return None
    return user_by_username(username)


@bp.before_app_request
def require_login() -> None:
    if request.endpoint in {'static', 'main.login', 'main.logout'}:
        return
    if request.path.startswith('/static'):
        return
    if 'user_id' not in session:
        return redirect(url_for('main.login'))


@bp.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = (request.form.get('username') or '').strip()
        password = request.form.get('password') or ''
        user = user_by_username(username)
        if user and user['password'] == password:
            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            return redirect(url_for('main.dashboard'))
        error = 'Invalid username or password.'
    return render_template('login.html', error=error)


@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('main.login'))


@bp.route('/dashboard')
def dashboard():
    user = current_user()
    if not user:
        return redirect(url_for('main.login'))
    counts = invoice_summary_counts()
    return render_template('dashboard.html', user=user, counts=counts)


@bp.route('/vendors')
def vendors():
    user = current_user()
    if not user:
        return redirect(url_for('main.login'))
    search_term = request.args.get('q', '').strip()
    page = max(1, int(request.args.get('page', 1)))
    rows, total = get_vendor_rows(search_term, page)
    pages = max(1, (total + 7) // 8)
    return render_template('vendors.html', rows=rows, q=search_term, page=page, pages=pages, total=total, showing_start=(page - 1) * 8 + 1 if total else 0, showing_end=min(page * 8, total), user=user)


@bp.route('/invoices')
def invoices():
    user = current_user()
    if not user:
        return redirect(url_for('main.login'))
    status_filter = request.args.get('status', 'all')
    page = max(1, int(request.args.get('page', 1)))
    rows, total = invoice_list(status_filter, page)
    pages = max(1, (total + 9) // 10)
    return render_template('invoices.html', rows=rows, page=page, pages=pages, total=total, status=status_filter, showing_start=(page - 1) * 10 + 1 if total else 0, showing_end=min(page * 10, total), user=user)


@bp.route('/invoices/new', methods=['GET', 'POST'])
def invoice_new():
    user = current_user()
    if not user:
        return redirect(url_for('main.login'))
    vendors = active_vendors()
    if request.method == 'POST':
        try:
            invoice_id = create_invoice_from_payload(request.form.to_dict(flat=True), None)
        except ValueError as exc:
            return render_template('invoice_new.html', vendors=vendors, user=user, today=current_app.config['TODAY'], error=str(exc)), 400
        return redirect(url_for('main.invoice_detail', invoice_id=invoice_id))
    return render_template('invoice_new.html', vendors=vendors, user=user, today=current_app.config['TODAY'])


@bp.route('/api/invoices', methods=['POST'])
def api_invoices():
    if not current_user():
        return jsonify({'error': 'Authentication required.'}), 401
    payload = request.get_json(silent=True) or {}
    try:
        invoice_id = create_invoice_from_payload(payload, None)
    except ValueError as exc:
        return jsonify({'error': str(exc)}), 400
    invoice = get_invoice(invoice_id)
    return jsonify({'success': True, 'invoice_id': invoice_id, 'confirmation_id': invoice['confirmation_id']})


@bp.route('/invoices/<int:invoice_id>')
def invoice_detail(invoice_id: int):
    user = current_user()
    if not user:
        return redirect(url_for('main.login'))
    invoice = get_invoice(invoice_id)
    if not invoice:
        return 'Not found', 404
    items = get_invoice_items(invoice_id)
    vendor = vendor_by_id(invoice['vendor_id'])
    return render_template('invoice_detail.html', invoice=invoice, items=items, vendor=vendor, user=user)


def get_vendor_rows(search_term: str, page: int) -> tuple[list[Any], int]:
    term = f'%{search_term.strip()}%'
    rows = fetch_all(
        '''
        SELECT * FROM vendors
        WHERE lower(name) LIKE lower(?) OR lower(vendor_id) LIKE lower(?)
        ORDER BY name ASC
        LIMIT ? OFFSET ?
        ''',
        (term, term, 8, (page - 1) * 8),
    )
    total = fetch_all(
        'SELECT COUNT(*) AS total FROM vendors WHERE lower(name) LIKE lower(?) OR lower(vendor_id) LIKE lower(?)',
        (term, term),
    )[0]['total']
    return rows, total


def create_invoice_from_payload(data: dict[str, Any], uploaded: Any) -> int:
    vendor_id = (data.get('vendor_id') or '').strip()
    invoice_no = (data.get('invoice_no') or data.get('invoiceNumber') or '').strip()
    invoice_date = (data.get('invoice_date') or data.get('invoiceDate') or '').strip() or current_app.config['TODAY']
    currency = (data.get('currency') or 'USD').strip().upper()
    payment_terms = (data.get('payment_terms') or data.get('paymentTerms') or 'Net 30').strip()
    notes = (data.get('notes') or '').strip()
    if not vendor_id:
        raise ValueError('Vendor is required.')
    if not invoice_no:
        raise ValueError('Invoice number is required.')
    if invoice_number_exists(invoice_no):
        raise ValueError('Invoice number already exists for this vendor.')
    vendor = vendor_by_id(vendor_id)
    if not vendor:
        raise ValueError('The selected vendor is not valid.')
    if vendor['status'] != 'Active':
        raise ValueError('The selected vendor is blocked and cannot receive new invoices.')
    if invoice_date > current_app.config['TODAY']:
        raise ValueError('Invoice date cannot be in the future.')

    line_items = data.get('line_items') or []
    if not line_items:
        for index in range(1, 11):
            description = (data.get(f'line_description_{index}') or '').strip()
            quantity = data.get(f'line_quantity_{index}', 0)
            unit_price = data.get(f'line_unit_price_{index}', 0)
            if description or quantity or unit_price:
                line_items.append({'description': description, 'quantity': quantity, 'unit_price': unit_price})
    if not line_items:
        raise ValueError('At least one line item is required.')

    normalized = []
    for item in line_items:
        description = (item.get('description') or '').strip()
        quantity = float(item.get('quantity') or 0)
        unit_price = float(item.get('unit_price') or 0)
        if not description:
            raise ValueError('Each line item requires a description.')
        if quantity <= 0:
            raise ValueError('Quantity must be greater than zero.')
        if unit_price <= 0:
            raise ValueError('Unit price must be greater than zero.')
        normalized.append({'description': description, 'quantity': int(quantity), 'unit_price': unit_price})
    if len(normalized) > 10:
        raise ValueError('Maximum 10 line items allowed.')

    attachment_name = ''
    if uploaded is not None and hasattr(uploaded, 'filename'):
        attachment_name = uploaded.filename
    if attachment_name and not attachment_name.lower().endswith('.pdf'):
        raise ValueError('Attachment must be a PDF file.')

    confirmation_id = next_confirmation_id()
    db = get_db()
    cursor = db.execute(
        'INSERT INTO invoices (invoice_no, vendor_id, invoice_date, currency, payment_terms, status, notes, attachment, confirmation_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
        (invoice_no, vendor_id, invoice_date, currency, payment_terms, 'Draft', notes, attachment_name, confirmation_id),
    )
    invoice_id = cursor.lastrowid
    for item in normalized:
        line_total = item['quantity'] * item['unit_price']
        db.execute(
            'INSERT INTO invoice_items (invoice_id, description, quantity, unit_price, line_total) VALUES (?, ?, ?, ?, ?)',
            (invoice_id, item['description'], item['quantity'], item['unit_price'], line_total),
        )
    db.commit()
    return invoice_id
