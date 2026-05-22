import os
from PIL import Image
import numpy as np

def crop_logo_to_bounding_box(input_path, output_path, bg_color_rgb=None, padding=30):
    # Load image
    img = Image.open(input_path).convert('RGBA')
    data = np.array(img)
    
    # If transparent, we find where alpha > 0
    # If opaque, we find where color differs from background
    if bg_color_rgb is not None:
        bg_np = np.array(bg_color_rgb)
        dist = np.linalg.norm(data[:, :, :3] - bg_np, axis=-1)
        mask = dist > 30  # threshold
    else:
        # Transparent: mask is alpha channel > 10
        mask = data[:, :, 3] > 10
        
    y_indices, x_indices = np.where(mask)
    if len(y_indices) == 0 or len(x_indices) == 0:
        print(f"No content found in {input_path}")
        return
        
    min_y, max_y = y_indices.min(), y_indices.max()
    min_x, max_x = x_indices.min(), x_indices.max()
    
    # Add padding, clamped to image boundaries
    height, width = mask.shape
    min_y = max(0, min_y - padding)
    max_y = min(height, max_y + padding)
    min_x = max(0, min_x - padding)
    max_x = min(width, max_x + padding)
    
    # Crop and save
    cropped_img = img.crop((min_x, min_y, max_x, max_y))
    cropped_img.save(output_path, 'PNG')
    print(f"Cropped {input_path} to {output_path} with padding {padding}. New size: {cropped_img.size}")

if __name__ == '__main__':
    # Crop the transparent logo (which is RGBA with transparency)
    crop_logo_to_bounding_box(
        'private_crm/images_crm/logo_transparent.png',
        'private_crm/images_crm/logo_transparent_cropped.png',
        bg_color_rgb=None,
        padding=25
    )
    
    # Crop the solid charcoal logo
    crop_logo_to_bounding_box(
        'private_crm/images_crm/logo_charcoal.png',
        'private_crm/images_crm/logo_charcoal_cropped.png',
        bg_color_rgb=[20, 20, 19],  # #141413 in RGB
        padding=25
    )
    
    # Crop the light warm sand logo
    crop_logo_to_bounding_box(
        'private_crm/images_crm/logo_light.png',
        'private_crm/images_crm/logo_light_cropped.png',
        bg_color_rgb=[245, 244, 237],  # #f5f4ed in RGB
        padding=25
    )
