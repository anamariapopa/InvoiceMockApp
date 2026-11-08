from app import create_app


def test_login_page_renders():
    app = create_app()
    client = app.test_client()
    response = client.get('/login')
    assert response.status_code == 200
    assert b'Sign in' in response.data


def test_dashboard_requires_login():
    app = create_app()
    client = app.test_client()
    response = client.get('/dashboard', follow_redirects=False)
    assert response.status_code == 302
    assert response.headers['Location'].endswith('/login')


def test_login_success_sets_session():
    app = create_app()
    client = app.test_client()
    response = client.post('/login', data={'username': 'ap.clerk', 'password': 'Clerk#2026'}, follow_redirects=False)
    assert response.status_code == 302
    assert response.headers['Location'].endswith('/dashboard')
