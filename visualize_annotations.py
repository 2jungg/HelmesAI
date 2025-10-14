import json
import os
import time
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt

def visualize_annotations(annotation_file, images_dir):
    """
    Visualizes annotations from a COCO-style annotation file on the corresponding images.

    Args:
        annotation_file (str): Path to the COCO JSON annotation file.
        images_dir (str): Path to the directory containing the images.
    """
    with open(annotation_file, 'r') as f:
        data = json.load(f)

    images = {img['id']: img for img in data['images']}
    annotations_by_image_id = {}
    for ann in data.get('annotations', []):
        img_id = ann['image_id']
        if img_id not in annotations_by_image_id:
            annotations_by_image_id[img_id] = []
        annotations_by_image_id[img_id].append(ann)

    categories = {cat['id']: cat['name'] for cat in data['categories']}

    # Sort images by id to ensure a consistent order
    sorted_image_ids = sorted(images.keys())

    for image_id in sorted_image_ids:
        image_info = images[image_id]
        image_path = os.path.join(images_dir, image_info['file_name'])

        if not os.path.exists(image_path):
            print(f"Image not found: {image_path}")
            continue

        image = Image.open(image_path).convert("RGB")
        draw = ImageDraw.Draw(image)
        
        try:
            # Use a truetype font if available, otherwise default.
            font = ImageFont.truetype("arial.ttf", 15)
        except IOError:
            font = ImageFont.load_default()

        if image_id in annotations_by_image_id:
            for ann in annotations_by_image_id[image_id]:
                bbox = ann['bbox']
                category_id = ann['category_id']
                category_name = categories.get(category_id, 'Unknown')

                x, y, w, h = bbox
                
                # Define colors for different categories
                color = "red" if category_name == "Helmet" else "blue"

                # Draw bounding box
                draw.rectangle([x, y, x + w, y + h], outline=color, width=3)
                
                # Draw label
                text_position = (x, y - 20) if y - 20 > 0 else (x, y + 5)
                draw.text(text_position, category_name, fill=color, font=font)

        plt.figure(figsize=(10, 10))
        plt.imshow(image)
        plt.title(f"Image: {image_info['file_name']}")
        plt.axis('off')
        plt.show(block=False)
        plt.pause(3)
        plt.close()

if __name__ == '__main__':
    ANNOTATION_FILE = 'dataset/annotations/annotations.json'
    IMAGES_DIR = 'dataset/images'
    visualize_annotations(ANNOTATION_FILE, IMAGES_DIR)
