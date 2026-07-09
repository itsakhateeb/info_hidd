# test_watermarking.py
import unittest
import numpy as np
from PIL import Image
from watermarking import embed_lsb, extract_lsb, embed_dct, extract_dct, embed_dwt, extract_dwt, image_to_array

class WatermarkingFunctionTestCase(unittest.TestCase):
    def setUp(self):
        self.test_image_path = 'test_image.jpg'
        self.secret_message = 'Test'
        image = np.zeros((64, 64, 3), dtype=np.uint8)  # 64x64 لتلبية متطلبات DCT
        img = Image.fromarray(image)
        img.save(self.test_image_path)

    def tearDown(self):
        if os.path.exists(self.test_image_path):
            os.remove(self.test_image_path)

    def test_embed_and_extract_lsb(self):
        image_array = image_to_array(self.test_image_path)
        watermarked_array = embed_lsb(image_array, self.secret_message)
        extracted_message = extract_lsb(watermarked_array)
        self.assertEqual(extracted_message, self.secret_message)

    def test_embed_and_extract_dct(self):
        image_array = image_to_array(self.test_image_path)
        watermarked_array = embed_dct(image_array, self.secret_message)
        extracted_message = extract_dct(watermarked_array)
        self.assertEqual(extracted_message, self.secret_message)

    def test_embed_and_extract_dwt(self):
        image_array = image_to_array(self.test_image_path)
        watermarked_array = embed_dwt(image_array, self.secret_message)
        extracted_message = extract_dwt(watermarked_array)
        self.assertEqual(extracted_message, self.secret_message)

    def test_message_too_large_lsb(self):
        image_array = image_to_array(self.test_image_path)
        long_message = "A" * 1000  # أكبر من السعة
        with self.assertRaises(ValueError):
            embed_lsb(image_array, long_message)

if __name__ == '__main__':
    unittest.main()