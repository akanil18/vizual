const API_URL = 'http://localhost:8000';

const uploadSection = document.getElementById('uploadSection');
const loadingSection = document.getElementById('loadingSection');
const errorSection = document.getElementById('errorSection');
const reportSection = document.getElementById('reportSection');
const uploadZone = document.getElementById('uploadZone');
const fileInput = document.getElementById('fileInput');
const reportFrame = document.getElementById('reportFrame');
const errorMessage = document.getElementById('errorMessage');
const retryBtn = document.getElementById('retryBtn');
const newReportBtn = document.getElementById('newReportBtn');

function showSection(section) {
  [uploadSection, loadingSection, errorSection, reportSection].forEach(el => el.classList.add('hidden'));
  section.classList.remove('hidden');
}

function showError(message) {
  errorMessage.textContent = message;
  showSection(errorSection);
}

async function uploadAndShowReport(file) {
  showSection(loadingSection);

  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await fetch(`${API_URL}/upload`, {
      method: 'POST',
      body: formData,
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      const detail = data.detail;
      const msg = Array.isArray(detail) ? detail[0]?.msg : (detail || response.statusText);
      throw new Error(msg || 'Upload failed');
    }

    const reportId = data.report_id;
    if (!reportId) {
      throw new Error('No report received');
    }

    reportFrame.src = `${API_URL}/report/${reportId}`;
    showSection(reportSection);
  } catch (err) {
    const msg = err.message || 'Failed to process file. Please try again.';
    showError(msg);
  }
}

function handleFile(file) {
  if (!file || !file.name.toLowerCase().endsWith('.csv')) {
    showError('Please select a valid CSV file.');
    return;
  }
  uploadAndShowReport(file);
}

// Drag and drop
uploadZone.addEventListener('click', () => fileInput.click());

uploadZone.addEventListener('dragover', (e) => {
  e.preventDefault();
  uploadZone.classList.add('dragover');
});

uploadZone.addEventListener('dragleave', () => {
  uploadZone.classList.remove('dragover');
});

uploadZone.addEventListener('drop', (e) => {
  e.preventDefault();
  uploadZone.classList.remove('dragover');
  const file = e.dataTransfer.files[0];
  if (file) handleFile(file);
});

fileInput.addEventListener('change', (e) => {
  const file = e.target.files[0];
  if (file) handleFile(file);
  fileInput.value = '';
});

retryBtn.addEventListener('click', () => {
  showSection(uploadSection);
});

newReportBtn.addEventListener('click', () => {
  reportFrame.src = '';
  showSection(uploadSection);
});
