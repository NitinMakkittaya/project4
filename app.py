import os
import cv2
import numpy as np
import uuid
from flask import Flask, render_template, request, jsonify, url_for
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['OUTPUT_FOLDER'] = 'static/outputs'
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024 # 20MB Limit

AI_MODELS = {
    'mosaic': 'models/mosaic.onnx',
    'candy': 'models/candy.onnx',
    'rain_princess': 'models/rain_princess.onnx',
    'udnie': 'models/udnie.onnx',
    'pointilism': 'models/pointilism.onnx'
}

def preserve_colors(original, stylized):
    """Transfers original colors onto the stylized image using LAB color space."""
    # Ensure dimensions match perfectly
    h, w = stylized.shape[:2]
    original_resized = cv2.resize(original, (w, h))
    
    # Convert to LAB
    orig_lab = cv2.cvtColor(original_resized, cv2.COLOR_BGR2LAB)
    stylized_lab = cv2.cvtColor(stylized, cv2.COLOR_BGR2LAB)
    
    # Take L (Lightness/Texture) from stylized, A and B (Color) from original
    merged_lab = cv2.merge((stylized_lab[:,:,0], orig_lab[:,:,1], orig_lab[:,:,2]))
    return cv2.cvtColor(merged_lab, cv2.COLOR_LAB2BGR)

def apply_algorithmic_style(image, style):
    """Applies complex OpenCV filters for non-AI styles."""
    if style == 'pencil':
        gray, color = cv2.pencilSketch(image, sigma_s=60, sigma_r=0.07, shade_factor=0.05)
        return color
    elif style == 'watercolor':
        return cv2.stylization(image, sigma_s=60, sigma_r=0.6)
    elif style == 'cartoon':
        # Edge-preserving blur + adaptive thresholding
        color = cv2.bilateralFilter(image, 9, 250, 250)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 2)
        return cv2.bitwise_and(color, color, mask=edges)
    return image

def process_image(input_path, output_path, style, intensity, keep_color):
    original_image = cv2.imread(input_path)
    h, w = original_image.shape[:2]
    
    # Standardize size for processing
    max_dim = 800
    if max(h, w) > max_dim:
        scale = max_dim / max(h, w)
        processing_image = cv2.resize(original_image, (int(w * scale), int(h * scale)))
    else:
        processing_image = original_image.copy()

    # Apply Style (AI or Algorithmic)
    if style in AI_MODELS:
        net = cv2.dnn.readNetFromONNX(AI_MODELS[style])
        blob = cv2.dnn.blobFromImage(processing_image, 1.0, (processing_image.shape[1], processing_image.shape[0]), mean=(0, 0, 0), swapRB=True, crop=False)
        net.setInput(blob)
        output = net.forward()[0]
        output = np.clip(output, 0.0, 255.0).transpose(1, 2, 0)
        stylized_image = cv2.cvtColor(output.astype(np.uint8), cv2.COLOR_RGB2BGR)
    else:
        stylized_image = apply_algorithmic_style(processing_image, style)

    # Apply Advanced Features
    if keep_color == 'true':
        stylized_image = preserve_colors(processing_image, stylized_image)
        
    if intensity < 1.0:
        # Resize original to match stylized exact dimensions for blending
        orig_resized = cv2.resize(processing_image, (stylized_image.shape[1], stylized_image.shape[0]))
        stylized_image = cv2.addWeighted(stylized_image, intensity, orig_resized, 1.0 - intensity, 0)

    cv2.imwrite(output_path, stylized_image)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/transform', methods=['POST'])
def transform():
    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400
    
    file = request.files['image']
    style = request.form.get('style', 'mosaic')
    intensity = float(request.form.get('intensity', 1.0))
    keep_color = request.form.get('keep_color', 'false')
    
    if file.filename == '':
        return jsonify({'error': 'No image selected'}), 400

    unique_id = str(uuid.uuid4())[:8]
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{unique_id}_{secure_filename(file.filename)}")
    output_filename = f"pro_{unique_id}.jpg"
    output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)
    
    file.save(input_path)
    
    try:
        process_image(input_path, output_path, style, intensity, keep_color)
        return jsonify({
            'success': True,
            'original_url': url_for('static', filename=f'uploads/{os.path.basename(input_path)}'),
            'stylized_url': url_for('static', filename=f'outputs/{output_filename}')
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)