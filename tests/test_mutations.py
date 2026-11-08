from app.mutations.engine import MutationEngine


def test_stage_resolution_defaults_to_zero():
    assert MutationEngine.resolve_active_stage(None) == 0


def test_demo_mutations_registered():
    stage = MutationEngine.get_mutations_for_stage(1)
    assert 'M-ATTR-01' in stage
    assert 'M-BEHAV-01' in stage
