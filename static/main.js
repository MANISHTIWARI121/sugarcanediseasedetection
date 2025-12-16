// static/js/main.js - preview + drag/drop + enable submit only when file selected
window.addEventListener('DOMContentLoaded', () => {
  const dropZone = document.getElementById('dropZone');
  const fileInput = document.getElementById('fileInput');
  const browseBtn = document.getElementById('browseBtn');
  const preview = document.getElementById('preview');
  const previewImg = document.getElementById('previewImg');
  const removeBtn = document.getElementById('removeBtn');
  const filename = document.getElementById('filename');
  const submitBtn = document.getElementById('submitBtn');
  const spinner = document.getElementById('spinner');

  function setSubmitEnabled(enabled) {
    if (!submitBtn) return;
    if (enabled) {
      submitBtn.removeAttribute('disabled');
      submitBtn.classList.remove('disabled');
    } else {
      submitBtn.setAttribute('disabled', 'disabled');
      submitBtn.classList.add('disabled');
    }
  }

  function showPreview(file) {
    const reader = new FileReader();
    reader.onload = e => {
      previewImg.src = e.target.result;
      preview.classList.remove('hidden');
      filename.textContent = file.name;
      setSubmitEnabled(true);
    };
    reader.readAsDataURL(file);
  }

  function clearSelection() {
    if (!fileInput) return;
    fileInput.value = '';
    preview.classList.add('hidden');
    previewImg.src = '';
    filename.textContent = '';
    setSubmitEnabled(false);
  }

  // initial state
  setSubmitEnabled(false);

  // click handlers
  if (browseBtn) browseBtn.addEventListener('click', () => fileInput.click());
  if (dropZone) dropZone.addEventListener('click', () => fileInput.click());

  // input change
  if (fileInput) fileInput.addEventListener('change', (ev) => {
    const file = ev.target.files && ev.target.files[0];
    if (!file) { clearSelection(); return; }
    showPreview(file);
  });

  // drag/drop
  if (dropZone) {
    dropZone.addEventListener('dragover', (e) => {
      e.preventDefault();
      dropZone.classList.add('hover');
    });
    dropZone.addEventListener('dragleave', (e) => {
      dropZone.classList.remove('hover');
    });
    dropZone.addEventListener('drop', (e) => {
      e.preventDefault();
      dropZone.classList.remove('hover');
      const file = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
      if (!file) return;
      try {
        const dt = new DataTransfer();
        dt.items.add(file);
        fileInput.files = dt.files;
      } catch (err) {
        // older browser fallback (input can't be set programmatically)
      }
      showPreview(file);
    });
  }

  if (removeBtn) removeBtn.addEventListener('click', () => clearSelection());
});
