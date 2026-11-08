from app import create_app


def test_happy_path_login_and_vendor_search():
    app = create_app()
    client = app.test_client()
    client.post('/login', data={'username': 'ap.clerk', 'password': 'Clerk#2026'}, follow_redirects=False)
    response = client.get('/vendors?q=Northwind')
    assert response.status_code == 200
    assert b'Northwind Supply' in response.data


def test_api_invoice_creation():
    app = create_app()
    client = app.test_client()
    client.post('/login', data={'username': 'ap.manager', 'password': 'Manager#2026'}, follow_redirects=False)
    response = client.post('/api/invoices', json={
        'vendor_id': 'VND-1001',
        'invoice_no': 'INV-NEW-001',
        'invoice_date': '2026-11-08',
        'currency': 'EUR',
        'payment_terms': 'Net 30',
        'line_items': [{'description': 'Consulting', 'quantity': 2, 'unit_price': 150.00}],
    })
    assert response.status_code == 200
    payload = response.get_json()
    assert 'confirmation_id' in payload
