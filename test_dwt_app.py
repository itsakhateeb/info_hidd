import numpy as np
from PIL import Image
import os
from watermarking import embed_dwt, extract_dwt, message_to_binary, DELIMITER

def main():
    # Create uploads directory if it doesn't exist
    uploads_dir = 'uploads'
    os.makedirs(uploads_dir, exist_ok=True)
    
    # Create a test image
    img = Image.new('RGB', (256, 256), color='white')
    test_img_path = os.path.join(uploads_dir, 'test_original.jpg')
    img.save(test_img_path)
    img_array = np.array(img)
    
    # Test message
    message = 'Hidden message'
    print(f'Test message: "{message}"')
    binary_message = message_to_binary(message)
    binary_with_delimiter = binary_message + DELIMITER
    print(f'Binary length: {len(binary_message)} bits')
    print(f'With delimiter: {len(binary_with_delimiter)} bits')
    
    # Embed watermark
    print('\nEmbedding watermark...')
    watermarked_array = embed_dwt(img_array, message, strength=100)
    watermarked_path = os.path.join(uploads_dir, 'test_watermarked.jpg')
    watermarked_img = Image.fromarray(watermarked_array)
    watermarked_img.save(watermarked_path)
    print(f'Watermarked image saved to: {watermarked_path}')
    
    # Extract from array directly
    print('\nExtracting from array directly:')
    extracted_from_array = extract_dwt(watermarked_array)
    print(f'Extracted message: "{extracted_from_array}"')
    
    # Read the saved image and extract
    print('\nExtracting from saved image:')
    saved_img = Image.open(watermarked_path)
    saved_array = np.array(saved_img)
    extracted_from_saved = extract_dwt(saved_array)
    print(f'Extracted message: "{extracted_from_saved}"')
    
    # Check success
    if extracted_from_array == message and extracted_from_saved == message:
        print('\nSUCCESS: DWT watermarking is working correctly!')
    else:
        print('\nFAILURE: DWT watermarking needs further fixing')
        if extracted_from_array != message:
            print(f' - Array extraction failed: got "{extracted_from_array}" instead of "{message}"')
        if extracted_from_saved != message:
            print(f' - Saved image extraction failed: got "{extracted_from_saved}" instead of "{message}"')

if __name__ == '__main__':
    main() 