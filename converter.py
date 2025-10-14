import json
import os
import xml.etree.ElementTree as ET
import shutil
from PIL import Image

def create_coco_structure():
    return {
        "info": {
            "year": "2024",
            "version": "1.0",
            "description": "Unified Helmet Dataset",
            "contributor": "Cline",
            "date_created": "2024-11-10T08:00:00+00:00"
        },
        "licenses": [],
        "categories": [
            {"id": 1, "name": "Helmet", "supercategory": "none"},
            {"id": 2, "name": "No helmet", "supercategory": "none"}
        ],
        "images": [],
        "annotations": []
    }

def process_shd_dataset(coco_data, base_dir, output_image_dir, image_id_offset, ann_id_offset):
    image_id_map = {}
    new_image_id = image_id_offset
    new_ann_id = ann_id_offset

    for subset in ["train", "valid", "test"]:
        json_path = os.path.join(base_dir, subset, "_annotations.coco.json")
        if not os.path.exists(json_path):
            continue

        with open(json_path, 'r') as f:
            data = json.load(f)

        cat_map = {cat['id']: cat['name'] for cat in data['categories']}

        for img_info in data['images']:
            old_image_id = img_info['id']
            old_filename = img_info['file_name']
            new_filename = f"shd_{subset}_{old_filename}"
            
            src_path = os.path.join(base_dir, subset, old_filename)
            dst_path = os.path.join(output_image_dir, new_filename)

            if os.path.exists(src_path):
                shutil.copy(src_path, dst_path)
                
                image_id_map[old_image_id] = new_image_id
                
                img_info['id'] = new_image_id
                img_info['file_name'] = new_filename
                coco_data['images'].append(img_info)
                
                new_image_id += 1

        for ann_info in data.get('annotations', []):
            old_cat_id = ann_info['category_id']
            cat_name = cat_map.get(old_cat_id)

            if cat_name == 'helmet':
                new_cat_id = 1
            elif cat_name == 'no_helmet':
                new_cat_id = 2
            else:
                continue

            old_image_id = ann_info['image_id']
            if old_image_id in image_id_map:
                ann_info['id'] = new_ann_id
                ann_info['image_id'] = image_id_map[old_image_id]
                ann_info['category_id'] = new_cat_id
                coco_data['annotations'].append(ann_info)
                new_ann_id += 1
                
    return new_image_id, new_ann_id

def process_helmet_detection_dataset(coco_data, base_dir, output_image_dir, image_id_offset, ann_id_offset):
    image_dir = os.path.join(base_dir, 'images')
    ann_dir = os.path.join(base_dir, 'annotations')
    
    new_image_id = image_id_offset
    new_ann_id = ann_id_offset

    for xml_file in os.listdir(ann_dir):
        if not xml_file.endswith('.xml'):
            continue

        tree = ET.parse(os.path.join(ann_dir, xml_file))
        root = tree.getroot()

        filename = root.find('filename').text
        size = root.find('size')
        width = int(size.find('width').text)
        height = int(size.find('height').text)

        new_filename = f"hd_{filename}"
        src_path = os.path.join(image_dir, filename)
        dst_path = os.path.join(output_image_dir, new_filename)

        if os.path.exists(src_path):
            shutil.copy(src_path, dst_path)

            coco_data['images'].append({
                "id": new_image_id,
                "width": width,
                "height": height,
                "file_name": new_filename,
                "license": 0,
                "flickr_url": "",
                "coco_url": "",
                "date_captured": "2024-11-10T08:00:00+00:00"
            })

            for obj in root.findall('object'):
                name = obj.find('name').text
                bndbox = obj.find('bndbox')
                xmin = int(bndbox.find('xmin').text)
                ymin = int(bndbox.find('ymin').text)
                xmax = int(bndbox.find('xmax').text)
                ymax = int(bndbox.find('ymax').text)
                
                w = xmax - xmin
                h = ymax - ymin

                if name == 'With Helmet':
                    new_cat_id = 1
                elif name == 'Without Helmet':
                    new_cat_id = 2
                else:
                    continue

                coco_data['annotations'].append({
                    "id": new_ann_id,
                    "image_id": new_image_id,
                    "category_id": new_cat_id,
                    "bbox": [xmin, ymin, w, h],
                    "area": w * h,
                    "segmentation": [],
                    "iscrowd": 0
                })
                new_ann_id += 1
            
            new_image_id += 1
            
    return new_image_id, new_ann_id


def main():
    output_dir = 'dataset'
    output_image_dir = os.path.join(output_dir, 'images')
    output_ann_dir = os.path.join(output_dir, 'annotations')
    
    os.makedirs(output_image_dir, exist_ok=True)
    os.makedirs(output_ann_dir, exist_ok=True)

    coco_data = create_coco_structure()

    shd_base_dir = 'ununified_dataset/Safety Helmet Detection -SHD-.v2i.coco'
    hd_base_dir = 'ununified_dataset/helmet-detection'

    image_id, ann_id = process_shd_dataset(coco_data, shd_base_dir, output_image_dir, 1, 1)
    process_helmet_detection_dataset(coco_data, hd_base_dir, output_image_dir, image_id, ann_id)

    with open(os.path.join(output_ann_dir, 'annotations.json'), 'w') as f:
        json.dump(coco_data, f, indent=4)

    print("Dataset unification complete.")

if __name__ == '__main__':
    main()
