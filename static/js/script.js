document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.getElementById('image-upload');
    const livePreview = document.getElementById('live-preview');
    const uploadPlaceholder = document.getElementById('upload-placeholder');
    const form = document.getElementById('upload-form');
    const loadingDiv = document.getElementById('loading');
    const galleryDiv = document.getElementById('gallery');
    const stylizedImg = document.getElementById('stylized-img');
    const downloadBtn = document.getElementById('download-btn');
    const intensitySlider = document.getElementById('intensity-slider');
    const intensityVal = document.getElementById('intensity-val');

    // Update Slider UI
    intensitySlider.addEventListener('input', (e) => {
        intensityVal.textContent = Math.round(e.target.value * 100) + '%';
    });

    // Handle Live Image Preview
    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = function(e) {
                livePreview.src = e.target.result;
                livePreview.classList.remove('hidden');
                uploadPlaceholder.classList.add('hidden');
            }
            reader.readAsDataURL(file);
        }
    });

    // Handle Form Submission
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // Check if an image is actually selected
        if (!fileInput.files.length) {
            alert('Please upload an image first.');
            return;
        }

        const formData = new FormData(form);

        // UI States
        galleryDiv.classList.add('hidden');
        loadingDiv.classList.remove('hidden');
        document.getElementById('generate-btn').disabled = true;

        try {
            const response = await fetch('/transform', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                stylizedImg.src = data.stylized_url;
                downloadBtn.href = data.stylized_url;

                loadingDiv.classList.add('hidden');
                galleryDiv.classList.remove('hidden');
                galleryDiv.scrollIntoView({ behavior: 'smooth' });
            } else {
                alert('Processing Error: ' + data.error);
                loadingDiv.classList.add('hidden');
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred while connecting to the AI engine.');
            loadingDiv.classList.add('hidden');
        } finally {
            document.getElementById('generate-btn').disabled = false;
        }
    });
});