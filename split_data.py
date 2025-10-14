import json
import os
import random
from google.cloud import storage

# Configuration
BUCKET_NAME = 'helmes-ai-us-region'
ANNOTATIONS_FILE = 'dataset/annotations/annotations.json'
IMAGE_DIR = 'dataset/images'
TRAIN_RATIO = 0.8

# Initialize GCS client
storage_client = storage.Client()
bucket = storage_client.bucket(BUCKET_NAME)

def upload_to_gcs(local_path, gcs_path):
    """Uploads a file to the specified GCS path."""
    blob = bucket.blob(gcs_path)
    blob.upload_from_filename(local_path)
    print(f"Uploaded {local_path} to gs://{BUCKET_NAME}/{gcs_path}")

def main():
    # Load annotations
    with open(ANNOTATIONS_FILE, 'r') as f:
        data = json.load(f)

    images = data['images']
    annotations = data['annotations']
    categories = data['categories']

    # Shuffle images
    random.shuffle(images)

    # Split images
    split_index = int(len(images) * TRAIN_RATIO)
    train_images = images[:split_index]
    val_images = images[split_index:]

    # Create a map of image_id to annotations
    image_id_to_annotations = {}
    for ann in annotations:
        image_id = ann['image_id']
        if image_id not in image_id_to_annotations:
            image_id_to_annotations[image_id] = []
        image_id_to_annotations[image_id].append(ann)

    # Process and upload training data
    for img in train_images:
        image_path = os.path.join(IMAGE_DIR, img['file_name'])
        gcs_image_path = f"dataset/images/train/{img['file_name']}"
        upload_to_gcs(image_path, gcs_image_path)

        label_path = os.path.splitext(image_path)[0] + '.txt'
        gcs_label_path = f"dataset/labels/train/{os.path.splitext(img['file_name'])[0] + '.txt'}"
        with open(label_path, 'w') as f:
            if img['id'] in image_id_to_annotations:
                for ann in image_id_to_annotations[img['id']]:
                    # Convert COCO format to YOLO format
                    x_center = (ann['bbox'][0] + ann['bbox'][2] / 2) / img['width']
                    y_center = (ann['bbox'][1] + ann['bbox'][3] / 2) / img['height']
                    width = ann['bbox'][2] / img['width']
                    height = ann['bbox'][3] / img['height']
                    f.write(f"{ann['category_id'] - 1} {x_center} {y_center} {width} {height}\n")
        upload_to_gcs(label_path, gcs_label_path)


    # Process and upload validation data
    for img in val_images:
        image_path = os.path.join(IMAGE_DIR, img['file_name'])
        gcs_image_path = f"dataset/images/val/{img['file_name']}"
        upload_to_gcs(image_path, gcs_image_path)

        label_path = os.path.splitext(image_path)[0] + '.txt'
        gcs_label_path = f"dataset/labels/val/{os.path.splitext(img['file_name'])[0] + '.txt'}"
        with open(label_path, 'w') as f:
            if img['id'] in image_id_to_annotations:
                for ann in image_id_to_annotations[img['id']]:
                    # Convert COCO format to YOLO format
                    x_center = (ann['bbox'][0] + ann['bbox'][2] / 2) / img['width']
                    y_center = (ann['bbox'][1] + ann['bbox'][3] / 2) / img['height']
                    width = ann['bbox'][2] / img['width']
                    height = ann['bbox'][3] / img['height']
                    f.write(f"{ann['category_id'] - 1} {x_center} {y_center} {width} {height}\n")
        upload_to_gcs(label_path, gcs_label_path)

    # Create and upload dataset.yaml for GCS
    print("\nGenerating and uploading dataset.yaml for GCS...")
    category_names = [cat['name'] for cat in categories]

    yaml_content = f"""
path: gs://{BUCKET_NAME}/dataset
train: images/train
val: images/val

nc: {len(categories)}
names: {category_names}
"""
    # Remove leading spaces from the YAML string
    yaml_content = '\n'.join(line.lstrip() for line in yaml_content.strip().split('\n'))

    local_yaml_path = 'dataset.yaml'
    with open(local_yaml_path, 'w') as f:
        f.write(yaml_content)

    gcs_yaml_path = 'dataset/dataset.yaml'
    upload_to_gcs(local_yaml_path, gcs_yaml_path)
    print(f"Successfully uploaded {local_yaml_path} to gs://{BUCKET_NAME}/{gcs_yaml_path}")


if __name__ == '__main__':
    main()
