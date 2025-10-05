
# Import flask and datetime module for showing date and time
import pickle

import numpy
import numpy as np
from flask import Flask
from flask import request, jsonify
import datetime
from flask_cors import CORS, cross_origin
from werkzeug.utils import secure_filename
import cv2
from new import quality
import os
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initializing flask app
app = Flask(__name__)
CORS(app, resources={
    r"/*": {
        "origins": "*",
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

x = datetime.datetime.now()
# Use a project-local upload folder (create if missing) instead of a hard-coded absolute path
IMAGE_UPLOAD_DIR = os.path.join(os.getcwd(), 'image')
os.makedirs(IMAGE_UPLOAD_DIR, exist_ok=True)
app.config['UPLOAD_FOLDER'] = IMAGE_UPLOAD_DIR

app.config['CORS_HEADERS'] = 'Content-Type'

# Route for seeing a data
@app.route('/soil', methods = ['GET','POST'])
def get_image():
    if 'image' not in request.files:
        return "No image found"
    # read image file string data
    file = request.files['image']
    path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(path)
    # filename = secure_filename(file.filename)
    # file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    res = quality(path)
    return res

@app.route('/disease', methods = ['GET','POST'])
def get_disease():
    if 'image' not in request.files:
        return jsonify({"error": "no_image", "message": "No image file was provided"}), 400
    
    try:
        # read image file string data
        file = request.files['image']
        if not file.filename:
            return jsonify({"error": "empty_filename", "message": "The uploaded file has no name"}), 400
            
        # Ensure filename is secure and create upload path
        filename = secure_filename(file.filename)
        path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # Ensure upload directory exists
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        # Save the file
        file.save(path)
        logger.info(f"Saved uploaded file to {path}")

        # Import tensorflow/keras only when needed
        import tensorflow as tf  # type: ignore
        from tensorflow import keras
        import pickle
    except ModuleNotFoundError:
        logger.error("TensorFlow not installed")
        return jsonify({
            "error": "tensorflow_not_installed",
            "message": "TensorFlow/Keras is required to run rice disease predictions."
        }), 500
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return jsonify({"error": "server_error", "message": str(e)}), 500

    # Check for model and label files
    model_path = os.path.join(os.getcwd(), "rice_disease_model.keras")
    label_path = os.path.join(os.getcwd(), "label")
    
    if not os.path.exists(model_path):
        return jsonify({"error": "model not found", "message": "Model file 'rice_disease_model.keras' not found"}), 400
    if not os.path.exists(label_path):
        return jsonify({"error": "label file not found", "message": "Label file not found"}), 400

    try:
        # Load the complete model
        model = keras.models.load_model(model_path)
        logger.info("Model loaded successfully")
        
        # Load label binarizer
        with open(label_path, 'rb') as f:
            lb = pickle.load(f)
        logger.info("Labels loaded successfully")

        # Read and preprocess the image
        frame = cv2.imread(path)
        if frame is None:
            raise ValueError("uploaded image could not be read")
            
        # Preprocess image
        mean = np.array([123.68, 116.779, 103.939], dtype="float32")
        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, (224, 224)).astype("float32")
        img -= mean
        
        # Make prediction
        preds = model.predict(np.expand_dims(img, axis=0), verbose=0)[0]
        i = int(np.argmax(preds))
        
        # Get label
        if hasattr(lb, 'classes_'):
            label = lb.classes_[i]
        elif isinstance(lb, (list, tuple)):
            label = lb[i]
        else:
            label = str(i)
            
        # Calculate confidence
        confidence = float(preds[i]) * 100
            
        return jsonify({
            "prediction": str(label), 
            "confidence": f"{confidence:.2f}%",
            "scores": preds.tolist()
        })
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        return jsonify({
            "error": "prediction_failed", 
            "message": f"Failed to process image: {str(e)}"
        }), 500
    finally:
        # Clean up uploaded file
        try:
            os.remove(path)
        except Exception as e:
            logger.warning(f"Failed to clean up uploaded file: {str(e)}")

@app.route('/wheatDisease', methods = ['GET','POST'])
def wheat_disease():
    if 'image' not in request.files:
        return "No image found"
    # read image file string data
    file = request.files['image']
    path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(path)
    # filename = secure_filename(file.filename)
    # file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    # Lazy-import the heavy ML module so the server can run without TensorFlow
    from wheat_disease_2 import show
    res = show(path)
    return res

@app.route('/', methods = ['GET'])
def hello():
    print("HELLO!")
    return "Yo!"

# Running app
if __name__ == '__main__':
    app.run(host='0.0.0.0',port=3001)