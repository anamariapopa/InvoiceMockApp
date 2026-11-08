from __future__ import annotations

REGISTRY: dict[str, dict[str, object]] = {
    'login.username': {'tag': 'input', 'id': 'input-login-username', 'name': 'username', 'type': 'text', 'required': True, 'placeholder': 'Username', 'label': 'Username', 'autocomplete': 'username', 'class': 'field-input'},
    'login.password': {'tag': 'input', 'id': 'input-login-password', 'name': 'password', 'type': 'password', 'required': True, 'placeholder': 'Password', 'label': 'Password', 'autocomplete': 'current-password', 'class': 'field-input'},
    'login.submit': {'tag': 'button', 'id': 'btn-login-submit', 'name': 'submit', 'type': 'submit', 'class': 'button-primary', 'text': 'Sign in'},
    'login.error': {'tag': 'div', 'id': 'login-error', 'class': 'form-error', 'text': ''},
    'nav.dashboard': {'tag': 'a', 'id': 'nav-dashboard', 'href': '/dashboard', 'class': 'nav-link', 'text': 'Dashboard'},
    'nav.vendors': {'tag': 'a', 'id': 'nav-vendors', 'href': '/vendors', 'class': 'nav-link', 'text': 'Vendors'},
    'nav.invoices': {'tag': 'a', 'id': 'nav-invoices', 'href': '/invoices', 'class': 'nav-link', 'text': 'Invoices'},
    'nav.logout': {'tag': 'a', 'id': 'nav-logout', 'href': '/logout', 'class': 'nav-link', 'text': 'Logout'},
    'vendors.search_input': {'tag': 'input', 'id': 'input-vendor-search', 'name': 'q', 'type': 'search', 'class': 'field-input', 'placeholder': 'Search vendors'},
    'vendors.search_button': {'tag': 'button', 'id': 'btn-vendor-search', 'type': 'submit', 'class': 'button-primary', 'text': 'Search'},
    'vendors.table': {'tag': 'table', 'id': 'vendor-table', 'class': 'data-table', 'name': 'vendors'},
    'vendors.next_page': {'tag': 'a', 'id': 'link-next-page', 'class': 'pagination-link', 'href': '#', 'text': 'Next'},
    'invoice.vendor_select': {'tag': 'select', 'id': 'select-invoice-vendor', 'name': 'vendor_id', 'class': 'field-input', 'label': 'Vendor'},
    'invoice.number': {'tag': 'input', 'id': 'input-invoice-number', 'name': 'invoice_no', 'type': 'text', 'class': 'field-input', 'label': 'Invoice number'},
    'invoice.date': {'tag': 'input', 'id': 'input-invoice-date', 'name': 'invoice_date', 'type': 'date', 'class': 'field-input', 'label': 'Invoice date'},
    'invoice.currency': {'tag': 'select', 'id': 'select-invoice-currency', 'name': 'currency', 'class': 'field-input', 'label': 'Currency'},
    'invoice.payment_terms': {'tag': 'div', 'id': 'invoice-payment-terms', 'class': 'choice-group', 'label': 'Payment terms'},
    'invoice.tax_rate': {'tag': 'select', 'id': 'select-tax-rate', 'name': 'tax_rate', 'class': 'field-input', 'label': 'Tax rate'},
    'invoice.notes': {'tag': 'textarea', 'id': 'textarea-invoice-notes', 'name': 'notes', 'class': 'field-input', 'label': 'Notes'},
    'invoice.attachment': {'tag': 'input', 'id': 'input-invoice-attachment', 'name': 'attachment', 'type': 'file', 'accept': '.pdf', 'class': 'field-input', 'label': 'Attachment'},
    'invoice.confirm_checkbox': {'tag': 'input', 'id': 'checkbox-invoice-confirm', 'name': 'confirm', 'type': 'checkbox', 'class': 'checkbox-input', 'label': 'I confirm the data is correct'},
    'invoice.submit': {'tag': 'button', 'id': 'btn-submit-invoice', 'type': 'submit', 'class': 'button-primary', 'text': 'Submit'},
    'invoice.add_line': {'tag': 'button', 'id': 'btn-add-line', 'type': 'button', 'class': 'button-secondary', 'text': 'Add line'},
    'modal.confirm': {'tag': 'div', 'id': 'modal-confirm', 'class': 'modal', 'text': 'Review and confirm'},
    'modal.submit_result': {'tag': 'div', 'id': 'modal-submit-result', 'class': 'modal', 'text': 'Invoice submitted'},
    'result.confirmation_id': {'tag': 'span', 'id': 'confirmation-id', 'class': 'confirmation-id', 'text': 'CNF-2026-000001'},
}


def get_registry() -> dict[str, dict[str, object]]:
    return REGISTRY.copy()


def get_registry_dump() -> dict[str, dict[str, object]]:
    return {key: dict(value) for key, value in REGISTRY.items()}
