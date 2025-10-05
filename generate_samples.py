import numpy as np
from PIL import Image
import os

def generate_samples():
    classes = ['brown_rust', 'healthy', 'yellow_rust', 'other_disease']
    for class_name in classes:
        for i in range(5):
            img = Image.fromarray(np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8))
            img.save(os.path.join('dataset', 'train', class_name, f'sample_{i}.png'))

if __name__ == '__main__':
    generate_samples()