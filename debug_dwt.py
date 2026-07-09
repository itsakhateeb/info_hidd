from watermarking import embed_dwt, extract_dwt, message_to_binary, binary_to_message, DELIMITER
import numpy as np
from PIL import Image
import pywt
import cv2

# Create a test image
img = Image.new('RGB', (256, 256), color='white')
img.save('test_img.jpg')
img_array = np.array(img)
print('Image size:', img.size)

# Test message
test_message = "Test"
binary_message = message_to_binary(test_message)
binary_message_with_delimiter = binary_message + DELIMITER
print(f"Binary message: {binary_message}")
print(f"Message with delimiter: {binary_message_with_delimiter}")
print(f"Message length: {len(binary_message_with_delimiter)} bits")

# Embedding
print('\nEmbedding...')
strength = 100  # Try a high strength for clearer signal
watermarked = embed_dwt(img_array, test_message, strength=strength)
img_watermarked = Image.fromarray(watermarked)
img_watermarked.save('test_watermarked.jpg')

# Check coefficients manually
print('\nAnalyzing DWT coefficients:')
# Original image
img_ycbcr = np.array(img.convert('YCbCr'))
y_channel = img_ycbcr[:, :, 0].astype(float)
coeffs_orig = pywt.wavedec2(y_channel, 'haar', level=1)
cA_orig, (cH_orig, cV_orig, cD_orig) = coeffs_orig[0], coeffs_orig[1]
print(f"Original cH min/max: {cH_orig.min()}/{cH_orig.max()}")

# Watermarked image
wm_ycbcr = np.array(img_watermarked.convert('YCbCr'))
y_channel_wm = wm_ycbcr[:, :, 0].astype(float)
coeffs_wm = pywt.wavedec2(y_channel_wm, 'haar', level=1)
cA_wm, (cH_wm, cV_wm, cD_wm) = coeffs_wm[0], coeffs_wm[1]
print(f"Watermarked cH min/max: {cH_wm.min()}/{cH_wm.max()}")

# Check the first few coefficients where message was embedded
print("\nFirst 50 cH coefficients (original vs watermarked):")
for i in range(min(50, len(binary_message_with_delimiter))):
    if i < len(binary_message_with_delimiter):
        bit = int(binary_message_with_delimiter[i])
        print(f"Bit {i}: {bit}, Original: {cH_orig.flatten()[i]:.1f}, Watermarked: {cH_wm.flatten()[i]:.1f}")
    else:
        print(f"Coef {i}: Original: {cH_orig.flatten()[i]:.1f}, Watermarked: {cH_wm.flatten()[i]:.1f}")

# Extracting
print('\nExtracting with extract_dwt function:')
extracted_msg = extract_dwt(watermarked)
print(f'Extracted message: {extracted_msg}')

# Manual extraction to debug
print('\nManual extraction:')
# Directly use the watermarked image
wm_ycbcr_direct = cv2.cvtColor(watermarked, cv2.COLOR_RGB2YCrCb)
y_channel_direct = wm_ycbcr_direct[:, :, 0].astype(float)
coeffs_direct = pywt.wavedec2(y_channel_direct, 'haar', level=1)
cA_direct, details_direct = coeffs_direct[0], coeffs_direct[1]
cH_direct = details_direct[0]  # Get the horizontal detail coefficients

# Check if the coefficients match
print(f"\nCheck if direct coefficients match:")
print(f"Direct cH min/max: {cH_direct.min()}/{cH_direct.max()}")
print(f"Image cH min/max: {cH_wm.min()}/{cH_wm.max()}")

# Take the first len(binary_message_with_delimiter) coefficients
flat_coeffs = cH_direct.flatten()
manual_binary = ""
print("\nExtracted bits from coefficients:")
for i in range(min(len(flat_coeffs), 60)):  # Check first 60 coefficients
    bit_value = "1" if flat_coeffs[i] < 0 else "0"
    manual_binary += bit_value
    if i < 50:  # Just print the first 50 for clarity
        print(f"Coef {i}: {flat_coeffs[i]:.1f} -> Bit: {bit_value}")
    # Check if we've found the delimiter
    if len(manual_binary) >= len(DELIMITER) and DELIMITER in manual_binary[-len(DELIMITER)*2:]:
        break

print(f"\nManual binary extraction: {manual_binary}")
if DELIMITER in manual_binary:
    delim_pos = manual_binary.find(DELIMITER)
    message_bits = manual_binary[:delim_pos]
    print(f"Found delimiter at position {delim_pos}")
    print(f"Message bits: {message_bits}")
    try:
        extracted = binary_to_message(message_bits)
        print(f"Manually extracted message: {extracted}")
    except:
        print("Error converting binary to message")
else:
    print("Delimiter not found in manual extraction")
    
# Fix the extract_dwt function directly here
print("\nAttempting direct fix:")
def fixed_extract_dwt(watermarked_array_rgb, wavelet='haar'):
    # Convert to YCrCb color space
    wm_ycbcr = cv2.cvtColor(watermarked_array_rgb, cv2.COLOR_RGB2YCrCb)
    # Get Y channel
    array_wm = wm_ycbcr[:, :, 0].astype(float)
    # Decompose with wavelet transform
    coeffs_wm = pywt.wavedec2(array_wm, wavelet, level=1)
    # Get horizontal detail coefficients
    cH = coeffs_wm[1][0]
    # Flatten coefficients
    flat_coeffs = cH.flatten()
    
    # Extract bits
    binary_data = ""
    for i in range(min(len(flat_coeffs), 500)):  # Check a reasonable number
        bit = '1' if flat_coeffs[i] < 0 else '0'
        binary_data += bit
        # Check for delimiter
        if len(binary_data) >= len(DELIMITER) and DELIMITER in binary_data[-len(DELIMITER)*2:]:
            delim_pos = binary_data.find(DELIMITER)
            message_bits = binary_data[:delim_pos]
            print(f"Fixed extraction found delimiter at position {delim_pos}")
            return binary_to_message(message_bits)
    
    return "[Error: Delimiter not found]"

fixed_result = fixed_extract_dwt(watermarked)
print(f"Fixed extraction result: {fixed_result}") 