from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from bs4 import BeautifulSoup, Tag


@dataclass(frozen=True)
class MutationSpec:
    id: str
    category: str
    description: str
    targets: list[str]
    params: dict[str, object]
    hook: Callable[[dict[str, object], dict[str, object]], dict[str, object]] | None = None
    structure_hook: Callable[[BeautifulSoup, dict[str, object]], None] | None = None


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


def _demo_css_hook(attrs: dict[str, object], params: dict[str, object]) -> dict[str, object]:
    sanitized = dict(attrs)
    classes = sanitized.get('class', '')
    class_names = list(map(str, classes)) if isinstance(classes, (list, tuple)) else str(classes).split()
    removed = params.get('remove', [])
    removed_classes = {str(class_name) for class_name in removed} if isinstance(removed, (list, tuple, set)) else set()
    class_names = [class_name for class_name in class_names if class_name not in removed_classes]
    mutated_class = params.get('class')
    if isinstance(mutated_class, str) and mutated_class and mutated_class not in class_names:
        class_names.append(mutated_class)
    sanitized['class'] = ' '.join(class_names)
    return sanitized


def _demo_structure_stage_two(soup: BeautifulSoup, _params: dict[str, object]) -> None:
    form = soup.find('form', id='invoice-form')
    grid = form.find(class_='split-grid') if form else None
    if form is None or grid is None:
        return

    field_groups = (
        ('Invoice identity', ('vendor_id', 'invoice_no')),
        ('Schedule and currency', ('invoice_date', 'currency')),
    )
    grouped_labels: list[tuple[str, list[Tag]]] = []
    for heading, names in field_groups:
        labels = []
        for name in names:
            control = form.find(attrs={'name': name})
            label = control.find_parent('label') if control else None
            if label is None:
                return
            labels.append(label)
        grouped_labels.append((heading, labels))

    layout = soup.new_tag('div', attrs={'class': 'mutation-stage-2-layout'})
    for heading, labels in grouped_labels:
        section = soup.new_tag('section', attrs={'class': 'mutation-stage-2-section'})
        title = soup.new_tag('h2')
        title.string = heading
        section.append(title)
        for label in labels:
            section.append(label.extract())
        layout.append(section)
    grid.replace_with(layout)


def _demo_structure_stage_three(soup: BeautifulSoup, _params: dict[str, object]) -> None:
    form = soup.find('form', id='invoice-form')
    if form is None:
        return

    grid = form.find(class_='split-grid')
    payment_terms = form.find('fieldset')
    line_items = form.find(class_='line-items-wrap')
    totals = form.find(class_='totals-box')
    checkbox = form.find(class_='checkbox-row')
    actions = form.find(class_='form-actions')
    sidebar_labels: list[Tag] = []
    for name in ('tax_rate', 'notes', 'attachment'):
        control = form.find(attrs={'name': name})
        label = control.find_parent('label') if control else None
        if label is None:
            return
        sidebar_labels.append(label)
    if any(node is None for node in (grid, payment_terms, line_items, totals, checkbox, actions)):
        return

    layout = soup.new_tag('div', attrs={'class': 'mutation-stage-3-layout'})
    primary = soup.new_tag('section', attrs={'class': 'mutation-stage-3-primary'})
    sidebar = soup.new_tag('aside', attrs={'class': 'mutation-stage-3-sidebar'})
    footer = soup.new_tag('footer', attrs={'class': 'mutation-stage-3-footer'})
    for node in (grid, payment_terms, line_items, totals):
        primary.append(node.extract())
    for label in sidebar_labels:
        sidebar.append(label.extract())
    footer.append(checkbox.extract())
    footer.append(actions.extract())
    layout.append(primary)
    layout.append(sidebar)
    form.append(layout)
    form.append(footer)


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
    'M-CSS-01': MutationSpec(
        id='M-CSS-01',
        category='css',
        description='Demo CSS-class mutation that replaces the invoice number field class.',
        targets=['invoice.number'],
        params={'class': 'volatile-control-stage-1', 'remove': ['field-input']},
        hook=_demo_css_hook,
    ),
    'M-CSS-02': MutationSpec(
        id='M-CSS-02',
        category='css',
        description='Demo CSS-class mutation that replaces the invoice date field class.',
        targets=['invoice.date'],
        params={'class': 'volatile-control-stage-2', 'remove': ['field-input']},
        hook=_demo_css_hook,
    ),
    'M-CSS-03': MutationSpec(
        id='M-CSS-03',
        category='css',
        description='Demo CSS-class mutation that replaces the vendor selector class.',
        targets=['invoice.vendor_select'],
        params={'class': 'volatile-control-stage-3', 'remove': ['field-input']},
        hook=_demo_css_hook,
    ),
    'M-STRUCT-02': MutationSpec(
        id='M-STRUCT-02',
        category='structure',
        description='Reorganizes the invoice form into separate identity and scheduling sections.',
        targets=[],
        params={},
        structure_hook=_demo_structure_stage_two,
    ),
    'M-STRUCT-03': MutationSpec(
        id='M-STRUCT-03',
        category='structure',
        description='Reorganizes the invoice form into primary, sidebar, and review sections.',
        targets=[],
        params={},
        structure_hook=_demo_structure_stage_three,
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
