# Video-Based Neural Style Transfer Pipeline

## Overview
A Python web application that applies Fast Neural Style Transfer (NST) to uploaded video files. The system decodes the video, applies a pre-trained neural network model to each frame to stylize the image, and re-encodes the frames into an output video file.

## Core Architecture
The system operates on a synchronous, localized processing pipeline:
* **Web Framework:** Flask handles file ingestion, temporary storage routing, and static file serving.
* **Inference Engine:** Utilizes the `cv2.dnn` (Deep Neural Network) module from OpenCV to load and execute pre-trained models.
* **Supported Model Architectures:** The engine handles both `.t7` (Torch) and `.onnx` serialization formats. 
* **Processing Logic:** Extracts frames via `cv2.VideoCapture`, performs a forward pass through the loaded NST model utilizing blob scaling (`cv2.dnn.blobFromImage`), and writes the stylized frames sequentially using `cv2.VideoWriter`.

## Technology Stack
* **Backend:** Python 3.10+, Flask
* **Computer Vision & Deep Learning:** OpenCV (`cv2`)
* **Array Operations:** NumPy
* **Supported Styles:** Candy, Composition VII, Mosaic, Pointillism, Rain Princess, Starry Night, Udnie.

## Installation & Execution

*Note: Video processing is executed synchronously on the CPU. Rendering time is directly proportional to video resolution, frame rate, and total duration.*

```bash
# 1. Clone the repository
git clone [https://github.com/YourUsername/Video-Neural-Style-Transfer.git](https://github.com/YourUsername/Video-Neural-Style-Transfer.git)
cd Video-Neural-Style-Transfer

# 2. Establish Virtual Environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install Dependencies
pip install -r requirements.txt

# 4. Fetch Pre-trained Models
# Run the setup script to download the necessary .onnx and .t7 weight files
python setup_models.py

# 5. Initialize the Server
python app.py
