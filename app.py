from flask import Flask, request, render_template, redirect, url_for, flash
import tensorflow as tf
import numpy as np
from PIL import Image, UnidentifiedImageError
import io, os, base64

app = Flask(__name__)
app.secret_key = "replace_this_with_a_random_secret"

# model / labels
CLASS_NAMES = ["Healthy", "Mosaic", "RedRot", "Rust", "Yellow"]
MODEL_PATH = os.path.join('model', 'sugarcane_model.tflite')
IMG_SIZE = (224, 224)

# Load TFLite model once at startup
interpreter = tf.lite.Interpreter(model_path=MODEL_PATH)
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()
print("Loaded TFLite model:", MODEL_PATH)
print("Input details:", input_details)
print("Output details:", output_details)

def predict_tflite_from_bytes(image_bytes):
    """Return (class_name, confidence_float) from image bytes."""
    img = Image.open(io.BytesIO(image_bytes)).convert('RGB').resize(IMG_SIZE)
    arr = np.array(img).astype(np.float32) / 255.0
    arr = np.expand_dims(arr, axis=0)

    # handle uint8 quantized input
    if input_details[0]['dtype'] == np.uint8:
        arr = (arr * 255).astype(np.uint8)

    interpreter.set_tensor(input_details[0]['index'], arr)
    interpreter.invoke()
    out = interpreter.get_tensor(output_details[0]['index'])[0]

    # dequantize output if needed
    if output_details[0]['dtype'] == np.uint8:
        scale, zero_point = output_details[0]['quantization']
        out = scale * (out - zero_point)

    probs = out.astype(np.float32)
    if probs.sum() > 0:
        probs = probs / probs.sum()
    idx = int(np.argmax(probs))
    return CLASS_NAMES[idx], float(probs[idx])

@app.route('/')
def index():
    return render_template('upload.html')

@app.route('/predict', methods=['POST'])
def predict():
    # ensure file part present
    if 'image' not in request.files:
        flash("No file part in the request.")
        return redirect(url_for('index'))

    f = request.files['image']
    if f.filename == '':
        flash("No file selected.")
        return redirect(url_for('index'))

    # basic file size check
    f.seek(0, os.SEEK_END)
    size = f.tell()
    f.seek(0)
    if size == 0:
        flash("Uploaded file is empty.")
        return redirect(url_for('index'))

    try:
        raw = f.read()
        # validate it's an image
        Image.open(io.BytesIO(raw)).convert('RGB')
    except UnidentifiedImageError:
        flash("Uploaded file is not a valid image. Please upload JPG/PNG.")
        return redirect(url_for('index'))
    except Exception as e:
        flash(f"Error reading image: {e}")
        return redirect(url_for('index'))

    # Do prediction
    try:
        classname, confidence = predict_tflite_from_bytes(raw)
    except Exception as e:
        flash(f"Inference error: {e}")
        return redirect(url_for('index'))

    # Encode image for display on result page
    mime = 'image/jpeg'
    # Attempt to detect PNG by simple header
    if raw[:8].startswith(b'\x89PNG'):
        mime = 'image/png'
    b64 = base64.b64encode(raw).decode('utf-8')
    data_uri = f"data:{mime};base64,{b64}"

    # Render result page (normal server render)
    return render_template('result.html',
                           classname=classname,
                           confidence=f"{confidence:.4f}",
                           image_data=data_uri)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
