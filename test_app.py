# test_app.py
import unittest
import os
import numpy as np
from PIL import Image
from app import app

class WatermarkingAppTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.client = self.app.test_client()
        self.test_image_path = 'test_image.jpg'

        # إنشاء صورة اختبارية
        image = np.zeros((100, 100, 3), dtype=np.uint8)
        img = Image.fromarray(image)
        img.save(self.test_image_path)

    def tearDown(self):
        if os.path.exists(self.test_image_path):
            os.remove(self.test_image_path)
        uploads = app.config['UPLOAD_FOLDER']
        for file in os.listdir(uploads):
            if file.startswith('image_') or file.startswith('test_image'):
                os.remove(os.path.join(uploads, file))

    def test_index_page_loads(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Image Watermarking Tool', response.data)

    def test_embed_watermark_lsb(self):
        with open(self.test_image_path, 'rb') as img:
            data = {
                'action': 'embed',
                'image_file': (img, 'test_image.jpg'),
                'secret_message': 'Test Message',
                'watermark_method': 'lsb'
            }
            response = self.client.post('/', data=data, content_type='multipart/form-data')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Watermark embedded using LSB', response.data)

    def test_invalid_file_type(self):
        with open('test.txt', 'w') as f:
            f.write('Invalid file')
        with open('test.txt', 'rb') as txt:
            data = {
                'action': 'embed',
                'image_file': (txt, 'test.txt'),
                'secret_message': 'Test Message',
                'watermark_method': 'lsb'
            }
            response = self.client.post('/', data=data, content_type='multipart/form-data')
        self.assertIn(b'Invalid file type', response.data)

if __name__ == '__main__':
    unittest.main()