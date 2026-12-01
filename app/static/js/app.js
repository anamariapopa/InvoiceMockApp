document.addEventListener('DOMContentLoaded', function () {
  const form = document.getElementById('invoice-form');
  if (!form) return;

  const confirmCheckbox = document.getElementById('invoice-confirm-checkbox');
  const submitButton = document.getElementById('btn-submit-invoice');
  const modal = document.getElementById('confirm-modal');
  const resultModal = document.getElementById('result-modal');
  const confirmSummary = document.getElementById('confirm-summary');
  const confirmSubmit = document.getElementById('confirm-submit');
  const cancelConfirm = document.getElementById('cancel-confirm');
  const invoiceNumberInput = form.querySelector('[name="invoice_no"]');
  const vendorSelect = form.querySelector('[name="vendor_id"]');

  function updateSubmitState() {
    submitButton.disabled = !confirmCheckbox.checked;
  }

  confirmCheckbox.addEventListener('change', updateSubmitState);
  updateSubmitState();

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    if (!confirmCheckbox.checked) {
      return;
    }
    const vendorText = vendorSelect.options[vendorSelect.selectedIndex]?.text || 'Vendor';
    const invoiceText = invoiceNumberInput.value || 'Invoice number';
    confirmSummary.innerHTML = '<p>Vendor: ' + vendorText + '</p><p>Invoice No.: ' + invoiceText + '</p>';
    modal.classList.remove('hidden');
  });

  cancelConfirm.addEventListener('click', function () {
    modal.classList.add('hidden');
  });

  confirmSubmit.addEventListener('click', function () {
    modal.classList.add('hidden');
    const payload = {
      vendor_id: vendorSelect.value,
      invoice_no: invoiceNumberInput.value,
      invoice_date: form.querySelector('[name="invoice_date"]').value,
      currency: form.querySelector('[name="currency"]').value,
      payment_terms: form.querySelector('[name="payment_terms"]:checked')?.value || 'Net 30',
      notes: form.querySelector('[name="notes"]').value,
      line_items: []
    };

    Array.from(form.querySelectorAll('tbody tr')).forEach(function (row) {
      const description = row.querySelector('input[name^="line_description_"]')?.value || '';
      const quantity = row.querySelector('input[name^="line_quantity_"]')?.value || 0;
      const unitPrice = row.querySelector('input[name^="line_unit_price_"]')?.value || 0;
      if (description || quantity || unitPrice) {
        payload.line_items.push({ description, quantity, unit_price: unitPrice });
      }
    });

    const spinner = document.createElement('div');
    spinner.className = 'form-error';
    spinner.textContent = 'Submitting...';
    form.insertBefore(spinner, form.firstChild);

    fetch('/api/invoices', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    }).then(function (response) {
      return response.json().then(function (data) {
        if (!response.ok) {
          throw new Error(data.error || 'Submission failed');
        }
        return data;
      });
    }).then(function (data) {
      function showResult() {
        spinner.remove();
        document.getElementById('result-confirmation-id').textContent = data.confirmation_id;
        resultModal.classList.remove('hidden');
      }

      if (submitButton.dataset.behavior === 'delay_after_submit') {
        window.setTimeout(showResult, 1000);
      } else {
        showResult();
      }
    }).catch(function (error) {
      spinner.textContent = error.message;
    });
  });

  const addLineButton = document.getElementById('add-line-button');
  if (addLineButton) {
    addLineButton.addEventListener('click', function () {
      const rows = form.querySelectorAll('#line-items-table tbody tr');
      if (rows.length >= 10) return;
      const nextIndex = rows.length + 1;
      const row = document.createElement('tr');
      row.innerHTML = '<td><input name="line_description_' + nextIndex + '" type="text" class="field-input" required></td>' +
        '<td><input name="line_quantity_' + nextIndex + '" type="number" min="1" step="1" class="field-input" value="1" required></td>' +
        '<td><input name="line_unit_price_' + nextIndex + '" type="number" min="0.01" step="0.01" class="field-input" value="1" required></td>' +
        '<td class="line-total-cell">0.00</td>' +
        '<td><button type="button" class="button-secondary remove-line">Remove</button></td>';
      form.querySelector('#line-items-table tbody').appendChild(row);
      row.querySelector('.remove-line').addEventListener('click', function () {
        row.remove();
      });
    });
  }

  form.querySelectorAll('.remove-line').forEach(function (button) {
    button.addEventListener('click', function () {
      const row = button.closest('tr');
      if (row && form.querySelectorAll('#line-items-table tbody tr').length > 1) {
        row.remove();
      }
    });
  });
});
