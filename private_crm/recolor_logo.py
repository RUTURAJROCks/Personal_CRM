import os
import numpy as np
from PIL import Image

def hex_to_rgb(hex_str):
    hex_str = hex_str.lstrip('#')
    return np.array([int(hex_str[i:i+2], 16) for i in (0, 2, 4)], dtype=float)

def recolor_logo(input_path, output_path, bg_hex, emblem_hex, text_hex, transparent_bg=False):
    # Load image
    img = Image.open(input_path).convert('RGBA')
    data = np.array(img, dtype=float)
    
    # Original key colors
    # Background is #050a30
    B = np.array([5.0, 10.0, 48.0])
    # Foreground is #f4f6fc
    F = np.array([244.0, 246.0, 252.0])
    
    # New target colors
    B_new = hex_to_rgb(bg_hex)
    F_emblem = hex_to_rgb(emblem_hex)
    F_text = hex_to_rgb(text_hex)
    
    height, width, _ = data.shape
    new_data = np.zeros_like(data)
    
    # Calculate luminance/intensity for interpolation
    # Simple L2 distance ratio or projection
    # Let's project each pixel's RGB onto the vector F - B
    vec_F_B = F - B
    norm_sq = np.dot(vec_F_B, vec_F_B)
    
    for y in range(height):
        # Determine whether we are in emblem or text region
        # Emblem is Y <= 520, Text is Y > 520
        F_new = F_emblem if y <= 520 else F_text
        
        for x in range(width):
            pixel_rgb = data[y, x, :3]
            
            # Project onto vector B -> F to find interpolation factor alpha
            vec_pixel = pixel_rgb - B
            alpha = np.dot(vec_pixel, vec_F_B) / norm_sq
            alpha = np.clip(alpha, 0.0, 1.0)
            
            # Blend RGB
            blended_rgb = (1.0 - alpha) * B_new + alpha * F_new
            
            # If transparent background is requested, map the alpha channel
            if transparent_bg:
                # Alpha of the final pixel is the interpolation factor
                # Fully background pixels become transparent
                new_data[y, x, :3] = F_new
                new_data[y, x, 3] = alpha * 255.0
            else:
                new_data[y, x, :3] = blended_rgb
                new_data[y, x, 3] = 255.0  # Opaque
                
    # Convert back to uint8 and save
    new_data = np.clip(new_data, 0, 255).astype(np.uint8)
    out_img = Image.fromarray(new_data, 'RGBA')
    out_img.save(output_path, 'PNG')
    print(f"Recolored logo saved successfully to {output_path}")

if __name__ == '__main__':
    # We will generate a solid dark charcoal version matching Claude's dark surfaces
    # Background: Near-Black Charcoal (#141413)
    # Emblem: Terracotta Clay (#c96442)
    # Text: Elevated Ivory (#faf9f5)
    recolor_logo(
        input_path='private_crm/images_crm/logo.png',
        output_path='private_crm/images_crm/logo_charcoal.png',
        bg_hex='#141413',
        emblem_hex='#c96442',
        text_hex='#faf9f5'
    )
    
    # We will also generate a transparent version where the background is completely transparent
    # and emblem is Terracotta Clay (#c96442) and text is Near-Black (#141413)
    recolor_logo(
        input_path='private_crm/images_crm/logo.png',
        output_path='private_crm/images_crm/logo_transparent.png',
        bg_hex='#141413',  # not used when transparent
        emblem_hex='#c96442',
        text_hex='#141413',
        transparent_bg=True
    )
    
    # And a light warm parchment version matching the main application background (#f5f4ed)
    recolor_logo(
        input_path='private_crm/images_crm/logo.png',
        output_path='private_crm/images_crm/logo_light.png',
        bg_hex='#f5f4ed',
        emblem_hex='#c96442',
        text_hex='#141413'
    )
