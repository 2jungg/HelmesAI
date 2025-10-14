import os
from ultralytics import YOLO
import argparse

# Get the model name from the command-line arguments
parser = argparse.ArgumentParser()
parser.add_argument('--model_name', type=str, default='yolov8n.pt', help='YOLO model name')
args = parser.parse_args()

# Load a model
model = YOLO(args.model_name)  # load a pretrained model (recommended for training)

# Define the GCS path for the dataset YAML file
gcs_dataset_yaml_path = 'gs://helmes-ai-us-region/dataset/dataset.yaml'

# Train the model
results = model.train(data=gcs_dataset_yaml_path, epochs=100, imgsz=640, project='gs://helmes-ai-us-region/yolov8-training-results')

# Export the model to ONNX format
success = model.export(format='onnx')
