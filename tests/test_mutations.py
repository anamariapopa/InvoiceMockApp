from app import create_app
from app.mutations.engine import MutationEngine


def test_stage_resolution_defaults_to_zero():
    assert MutationEngine.resolve_active_stage(None) == 0


def test_demo_mutations_registered():
    stage = MutationEngine.get_mutations_for_stage(1)
    assert 'M-ATTR-01' in stage
    assert 'M-BEHAV-01' in stage


def test_stage_one_mutations_change_invoice_form():
    app = create_app()
    client = app.test_client()
    client.post('/login', data={'username': 'ap.clerk', 'password': 'Clerk#2026'})

    baseline = client.get('/invoices/new')
    mutated = client.get('/invoices/new?mutation_stage=1')

    assert b'id="input-invoice-number"' in baseline.data
    assert b'id="input-invoice-number-mutated"' in mutated.data
    assert b'class="field-input mutation-demo"' in mutated.data
    assert b'data-behavior="delay_after_submit"' in mutated.data


def test_query_stage_is_remembered_for_later_pages():
    app = create_app()
    client = app.test_client()
    client.get('/login?mutation_stage=1')

    response = client.get('/login')

    assert b'"mutation_stage": 1' in response.data


def test_stages_two_and_three_rename_different_form_fields():
    app = create_app()
    client = app.test_client()
    client.post('/login', data={'username': 'ap.clerk', 'password': 'Clerk#2026'})

    stage_two = client.get('/invoices/new?mutation_stage=2')
    stage_three = client.get('/invoices/new?mutation_stage=3')

    assert b'id="input-invoice-date-mutated"' in stage_two.data
    assert b'id="input-invoice-number"' in stage_two.data
    assert b'id="select-invoice-vendor-mutated"' in stage_three.data
    assert b'id="input-invoice-date"' in stage_three.data
