(function () {
  'use strict';

  const form = document.getElementById('problem-form');
  const submitBtn = document.getElementById('submit-btn');
  const resultSection = document.getElementById('result-section');
  const resultText = document.getElementById('result-text');
  const copyBtn = document.getElementById('copy-btn');
  const downloadPdfBtn = document.getElementById('download-pdf-btn');
  const messageEl = document.getElementById('message');

  function showMessage(text, type) {
    messageEl.textContent = text;
    messageEl.className = 'message visible ' + (type || 'success');
    messageEl.setAttribute('aria-live', 'polite');
    setTimeout(function () {
      messageEl.classList.remove('visible');
    }, 4000);
  }

  function setLoading(loading) {
    submitBtn.disabled = loading;
    submitBtn.classList.toggle('loading', loading);
  }

  form.addEventListener('submit', async function (e) {
    e.preventDefault();
    const name = document.getElementById('user-name').value.trim();
    const apiKey = document.getElementById('api-key').value.trim();
    const problem = document.getElementById('informal-problem').value.trim();
    const outputType = document.getElementById('output-type').value;

    setLoading(true);
    resultSection.setAttribute('aria-hidden', 'true');

    try {
      const origin = window.location.origin;
      const base = (origin && origin !== 'null' && !origin.startsWith('file')) ? origin : 'http://localhost:5000';
      const apiUrl = base + '/api/formalize';
      const res = await fetch(apiUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: name,
          apiKey: apiKey,
          informalProblem: problem,
          outputType: outputType
        })
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || 'Something went wrong');
      }

      resultText.textContent = data.formalText || '';
      resultSection.setAttribute('aria-hidden', 'false');
      showMessage('Formal text generated.', 'success');
    } catch (err) {
      const msg = err.message || '';
      const isNetwork = err.name === 'TypeError' && (msg.includes('fetch') || msg.includes('Failed'));
      showMessage(
        isNetwork
          ? 'Could not reach server. Run "python app.py" and open http://localhost:5000'
          : (msg || 'Something went wrong.'),
        'error'
      );
      console.error(err);
    } finally {
      setLoading(false);
    }
  });

  copyBtn.addEventListener('click', function () {
    const text = resultText.textContent;
    if (!text) {
      showMessage('No text to copy.', 'error');
      return;
    }
    navigator.clipboard.writeText(text).then(
      function () {
        showMessage('Copied to clipboard.', 'success');
      },
      function () {
        showMessage('Copy failed.', 'error');
      }
    );
  });

  downloadPdfBtn.addEventListener('click', function () {
    const text = resultText.textContent;
    if (!text) {
      showMessage('No text to download.', 'error');
      return;
    }
    try {
      const { jsPDF } = window.jspdf;
      const doc = new jsPDF({ format: 'a4', unit: 'mm' });
      const margin = 20;
      const pageWidth = doc.internal.pageSize.getWidth();
      const maxWidth = pageWidth - margin * 2;
      const lineHeight = 6;
      const lines = doc.splitTextToSize(text, maxWidth);
      let y = margin;
      const pageHeight = doc.internal.pageSize.getHeight();

      for (let i = 0; i < lines.length; i++) {
        if (y + lineHeight > pageHeight - margin) {
          doc.addPage();
          y = margin;
        }
        doc.text(lines[i], margin, y);
        y += lineHeight;
      }

      const fileName = 'formal-report-' + new Date().toISOString().slice(0, 10) + '.pdf';
      doc.save(fileName);
      showMessage('PDF downloaded.', 'success');
    } catch (err) {
      showMessage('PDF download failed.', 'error');
      console.error(err);
    }
  });
})();
