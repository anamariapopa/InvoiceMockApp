from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class MutationSpec:
    id: str
    category: str
    description: str
    targets: list[str]
    params: dict[str, object]
    hook: Callable[[dict[str, object], dict[str, object]], dict[str, object]]


def _demo_attribute_hook(attrs: dict[str, object], params: dict[str, object]) -> dict[str, object]:
    sanitized = dict(attrs)
    sanitized['id'] = params.get('id', sanitized.get('id'))
    classes = sanitized.get('class', '')
    class_string = ' '.join(map(str, classes)) if isinstance(classes, (list, tuple)) else str(classes)
    if class_string:
        sanitized['class'] = f'{class_string} mutation-demo'
    else:
        sanitized['class'] = 'mutation-demo'
    return sanitized


def _demo_behavior_hook(attrs: dict[str, object], params: dict[str, object]) -> dict[str, object]:
    sanitized = dict(attrs)
    sanitized['data-behavior'] = params.get('behavior', 'demo')
    return sanitized


CATALOG: dict[str, MutationSpec] = {
    'M-ATTR-01': MutationSpec(
        id='M-ATTR-01',
        category='attribute',
        description='Demo attribute mutation that renames a target element id for mutation testing.',
        targets=['invoice.number'],
        params={'id': 'input-invoice-number-mutated'},
        hook=_demo_attribute_hook,
    ),
    'M-ATTR-02': MutationSpec(
        id='M-ATTR-02',
        category='attribute',
        description='Demo attribute mutation that renames the invoice date field id.',
        targets=['invoice.date'],
        params={'id': 'input-invoice-date-mutated'},
        hook=_demo_attribute_hook,
    ),
    'M-ATTR-03': MutationSpec(
        id='M-ATTR-03',
        category='attribute',
        description='Demo attribute mutation that renames the vendor selector id.',
        targets=['invoice.vendor_select'],
        params={'id': 'select-invoice-vendor-mutated'},
        hook=_demo_attribute_hook,
    ),
    'M-BEHAV-01': MutationSpec(
        id='M-BEHAV-01',
        category='behavior',
        description='Demo behaviour mutation that exposes a custom flag to client-side JS.',
        targets=['invoice.submit'],
        params={'behavior': 'delay_after_submit'},
        hook=_demo_behavior_hook,
    ),
}
