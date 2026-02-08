document.addEventListener('DOMContentLoaded', function () {
    setupFileUpload();
    setupSettings();
});

function setupFileUpload() {
    const fileInput = document.getElementById('fileInput');
    if (!fileInput) return;

    fileInput.addEventListener('change', async function (e) {
        const file = e.target.files[0];
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);

        try {
            showNotification('Uploading...', 'info');
            const response = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });

            if (response.ok) {
                showNotification('Upload successful', 'success');
                setTimeout(() => window.location.reload(), 1000);
            } else {
                let errorMsg = 'Upload failed';
                try {
                    const data = await response.json();
                    errorMsg = data.error || errorMsg;
                } catch (e) {
                    if (response.status === 413) {
                        errorMsg = 'File too large (Max 500MB)';
                    } else {
                        errorMsg = `Server Error: ${response.status}`;
                    }
                }
                showNotification(errorMsg, 'error');
            }
        } catch (error) {
            console.error('Error:', error);
            showNotification('Upload error', 'error');
        }
    });
}

function deleteAd(id) {
    if (!confirm('Are you sure you want to delete this ad?')) return;

    fetch(`/api/delete_ad/${id}`, {
        method: 'DELETE'
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const el = document.querySelector(`.ad-item[data-id="${id}"]`);
                if (el) el.remove();
                showNotification('Ad deleted', 'success');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showNotification('Delete failed', 'error');
        });
}

function saveSettings() {
    const imageDuration = document.getElementById('imageDuration').value;

    fetch('/api/settings', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            image_duration: imageDuration
        })
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                showNotification('Settings saved', 'success');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            showNotification('Save failed', 'error');
        });
}

function showNotification(message, type = 'info') {
    const div = document.createElement('div');
    div.className = `notification ${type}`;
    div.textContent = message;
    document.body.appendChild(div);

    // Animation
    setTimeout(() => div.classList.add('show'), 10);

    setTimeout(() => {
        div.classList.remove('show');
        setTimeout(() => div.remove(), 300);
    }, 3000);
}
