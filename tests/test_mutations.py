from bs4 import BeautifulSoup

from app import create_app
from app.mutations.engine import MutationEngine


def test_stage_resolution_defaults_to_zero():
    assert MutationEngine.resolve_active_stage(None) == 0


def test_demo_mutations_registered():
    stage = MutationEngine.get_mutations_for_stage(1)
    assert 'M-ATTR-01' in stage
    assert 'M-CSS-01' in stage
    assert 'M-BEHAV-01' in stage


def test_stage_one_mutations_change_invoice_form():
    app = create_app()
    client = app.test_client()
    client.post('/login', data={'username': 'ap.clerk', 'password': 'Clerk#2026'})

    baseline = client.get('/invoices/new')
    mutated = client.get('/invoices/new?mutation_stage=1')

    assert b'id="input-invoice-number"' in baseline.data
    assert b'id="input-invoice-number-mutated"' in mutated.data
    assert b'class="mutation-demo volatile-control-stage-1"' in mutated.data
    assert b'class="field-input"' in baseline.data
    assert b'data-behavior="delay_after_submit"' in mutated.data


def test_query_stage_is_remembered_for_later_pages():
    app = create_app()
    client = app.test_client()
    client.get('/login?mutation_stage=1')

    response = client.get('/login')

    assert b'"mutation_stage": 1' in response.data


def test_stages_two_and_three_restructure_the_invoice_form():
    app = create_app()
    client = app.test_client()
    client.post('/login', data={'username': 'ap.clerk', 'password': 'Clerk#2026'})

    stage_two = client.get('/invoices/new?mutation_stage=2')
    stage_three = client.get('/invoices/new?mutation_stage=3')
    stage_two_dom = BeautifulSoup(stage_two.data, 'html.parser')
    stage_three_dom = BeautifulSoup(stage_three.data, 'html.parser')

    assert b'id="input-invoice-date-mutated"' in stage_two.data
    assert b'id="input-invoice-number"' in stage_two.data
    assert b'class="mutation-demo volatile-control-stage-2"' in stage_two.data
    assert stage_two_dom.select_one('#invoice-form > .split-grid') is None
    assert stage_two_dom.select_one(
        '#invoice-form > .mutation-stage-2-layout .mutation-stage-2-section '
        'input[name="invoice_date"]'
    ) is not None
    assert stage_two_dom.select_one(
        '#invoice-form > .split-grid > label:nth-child(3) input'
    ) is None

    assert b'id="select-invoice-vendor-mutated"' in stage_three.data
    assert b'id="input-invoice-date"' in stage_three.data
    assert b'class="mutation-demo volatile-control-stage-3"' in stage_three.data
    assert stage_three_dom.select_one('#invoice-form > .split-grid') is None
    assert stage_three_dom.select_one(
        '#invoice-form > .mutation-stage-3-layout .mutation-stage-3-primary '
        '.split-grid select[name="vendor_id"]'
    ) is not None
    assert stage_three_dom.select_one(
        '#invoice-form > .split-grid select[name="vendor_id"]'
    ) is None
    assert stage_three_dom.select_one(
        '#invoice-form > .mutation-stage-3-footer .form-actions'
    ) is not None
