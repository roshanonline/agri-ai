"""Train a rice disease classification model and save weights.

This script:
1. Creates a VGG19-based model for rice disease classification
2. Trains the model on the rice disease dataset
3. Saves the model architecture and weights
"""

import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, Model
from tensorflow.keras.models import save_model, load_model
from tensorflow.keras.applications import VGG19
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.preprocessing import LabelBinarizer
import pickle
import logging
import shutil

# Configure TensorFlow to handle GPU memory growth
try:
    gpus = tf.config.experimental.list_physical_devices('GPU')
    if gpus:
        for gpu in gpus:
            tf.config.experimental.set_memory_growth(gpu, True)
except Exception as e:
    print("GPU configuration failed:", e)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_model():
    """Create the VGG19-based model architecture for rice disease classification."""
    try:
        # Load VGG19 with pre-trained ImageNet weights
        base_model = VGG19(weights='imagenet', include_top=False, input_shape=(224, 224, 3))
        
        # Freeze the base model layers
        for layer in base_model.layers:
            layer.trainable = False

        # Add custom top layers
        x = layers.AveragePooling2D(pool_size=(5,5), strides=(5,5))(base_model.output)
        x = layers.Flatten()(x)
        x = layers.Dense(256, activation='relu')(x)
        x = layers.Dropout(0.4)(x)
        predictions = layers.Dense(3, activation='softmax')(x)  # 3 classes for rice diseases

        # Create model
        model = Model(inputs=base_model.input, outputs=predictions)
        return model
        
    except Exception as e:
        logger.error(f"Error creating model: {str(e)}")
        raise

def main():
    # Create new model architecture for rice diseases
    logger.info("Creating new model architecture for rice diseases")
    model = create_model()
    
    # Save the model architecture
    model_json = model.to_json()
    with open('model.json', 'w') as f:
        f.write(model_json)
    logger.info("Saved model architecture to model.json")
    
    # Configure the model for training
    model.compile(
        optimizer='adam',
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    # Create data generators for image augmentation
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True,
        fill_mode='nearest',
        validation_split=0.2
    )
    
    # Set up training and validation data generators
    batch_size = 16
    train_generator = train_datagen.flow_from_directory(
        'dataset/train',
        target_size=(224, 224),
        batch_size=batch_size,
        class_mode='categorical',
        subset='training'
    )

    validation_generator = train_datagen.flow_from_directory(
        'dataset/train',
        target_size=(224, 224),
        batch_size=batch_size,
        class_mode='categorical',
        subset='validation'
    )

    # Train the model
    logger.info("Training model...")
    # Train with early stopping to prevent overfitting
    early_stopping = tf.keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=5,
        restore_best_weights=True
    )

    # Calculate steps per epoch with ceiling division to ensure all samples are used
    steps_per_epoch = -(-train_generator.samples // batch_size)  # ceiling division
    validation_steps = -(-validation_generator.samples // batch_size)  # ceiling division
    
    history = model.fit(
        train_generator,
        steps_per_epoch=steps_per_epoch,
        epochs=10,  
        validation_data=validation_generator,
        validation_steps=validation_steps,
        callbacks=[early_stopping]
    )
    
    # Create label mapping before saving anything
    label_mapping = {i: class_name for i, class_name in enumerate(train_generator.class_indices)}
    
    # Save the model weights and architecture
    try:
        logger.info("Saving model weights and architecture...")
        # Save complete model with weights in Keras format
        model.save('rice_disease_model.keras')
        logger.info("Model saved successfully to 'rice_disease_model.keras'")
        
        # Save the label mapping
        with open('label', 'wb') as f:
            pickle.dump(label_mapping, f)
        logger.info("Label mapping saved successfully")
    except Exception as e:
        logger.error(f"Error saving model: {str(e)}")
        raise
    
    logger.info("Training completed successfully!")
    logger.info(f"Model saved to 'rice_disease_model.keras'")
    logger.info(f"Class mapping: {label_mapping}")
    logger.info(f"Classes found: {', '.join(label_mapping.values())}")
    logger.info("You can now use this model for disease prediction.")

if __name__ == '__main__':
    main()