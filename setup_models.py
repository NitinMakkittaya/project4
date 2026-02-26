import os
import requests

def download_file(url, filepath):
    print(f"Downloading {filepath}...")
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"✅ Success: {filepath}")
    except Exception as e:
        print(f"❌ Failed: {e}")

def setup():
    for d in ['models', 'static/uploads', 'static/outputs']:
        os.makedirs(d, exist_ok=True)

    base_url = "https://github.com/onnx/models/raw/main/validated/vision/style_transfer/fast_neural_style/model/"
    models = {
        "models/mosaic.onnx": base_url + "mosaic-9.onnx",
        "models/candy.onnx": base_url + "candy-9.onnx",
        "models/rain_princess.onnx": base_url + "rain-princess-9.onnx",
        "models/udnie.onnx": base_url + "udnie-9.onnx",
        "models/pointilism.onnx": base_url + "pointilism-9.onnx"
    }

    print("Initializing Pro Studio Setup...")
    for path, url in models.items():
        if not os.path.exists(path):
            download_file(url, path)
    print("Setup Complete.")

if __name__ == "__main__":
    setup()