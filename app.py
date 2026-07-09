import os
import time
import traceback
import logging
from flask import Flask, render_template, request, flash, send_from_directory, redirect, url_for
from werkzeug.utils import secure_filename
import numpy as np
from PIL import Image
from watermarking import (
    image_to_array, embed_lsb, extract_lsb, embed_dct, extract_dct,
    embed_dwt, extract_dwt, attack_jpeg, attack_blur, attack_salt_pepper,
    attack_rotate, attack_translate, calculate_metrics, message_to_binary, DELIMITER
)
import pywt
logging.basicConfig(
    filename='app.log',
    level=logging.DEBUG,
    format='%(asctime)s %(levelname)s: %(message)s'
)
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.secret_key = 'your-secret-key-here'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'tiff'}
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
def generate_filename(original_filename, prefix):
    base, ext = os.path.splitext(original_filename)
    counter = 1
    new_filename = f"{prefix}_{base}{ext}"
    while os.path.exists(os.path.join(app.config['UPLOAD_FOLDER'], new_filename)):
        new_filename = f"{prefix}_{base}_{counter}{ext}"
        counter += 1
    return new_filename
def get_safe_path(filename):
    if not filename:
        return None
    path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    return path if os.path.exists(path) else None
def save_image(array, filename):
    img = Image.fromarray(array.astype(np.uint8), 'RGB')
    img.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
def clean_old_files(folder_path, max_age_seconds=3600):
    current_time = time.time()
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        if os.path.isfile(file_path):
            file_age = current_time - os.path.getmtime(file_path)
            if file_age > max_age_seconds:
                try:
                    os.remove(file_path)
                    logging.info(f"Deleted old file: {file_path} (age: {file_age:.2f} seconds)")
                except Exception as e:
                    logging.error(f"Failed to delete old file {file_path}: {str(e)}")
def clear_uploads_folder(folder_path):
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        if os.path.isfile(file_path):
            try:
                os.remove(file_path)
                logging.info(f"Cleared file during reset: {file_path}")
            except Exception as e:
                logging.error(f"Failed to clear file {file_path} during reset: {str(e)}")
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
@app.route('/reset', methods=['POST'])
def reset():
    try:
        clear_uploads_folder(app.config['UPLOAD_FOLDER'])
        flash('Page has been reset successfully.', 'success')
    except Exception as e:
        flash(f"Error during reset: {str(e)}", 'error')
        logging.error(f"Error during reset: {str(e)}")
    return redirect(url_for('index'))
@app.route('/', methods=['GET', 'POST'])
def index():
    clean_old_files(app.config['UPLOAD_FOLDER'])
    context = {
        'original_filename': None,
        'watermarked_filename': None,
        'attacked_filename': None,
        'original_message': None,
        'extracted_message': None,
        'metrics': None,
        'last_method': None,
        'corruption_detected': False # <--- ADD DEFAULT VALUE HERE
    }
    if request.method == 'POST':
        context.update({
            'original_filename': request.form.get('original_filename'),
            'watermarked_filename': request.form.get('watermarked_filename'),
            'attacked_filename': request.form.get('attacked_filename'),
            'original_message': request.form.get('original_message_text'),
            'last_method': request.form.get('last_method')
        })
        action = request.form.get('action')
        current_message_input = request.form.get('secret_message', '')
        try:
            if action == 'embed':
                if 'image_file' not in request.files:
                    flash('No image file part in request!', 'error')
                    return render_template('index.html', **context)
                file = request.files['image_file']
                original_path_to_embed = None
                if file.filename == '':
                    if not context['original_filename']:
                        flash('No image file selected!', 'error')
                        return render_template('index.html', **context)
                    original_path_to_embed = get_safe_path(context['original_filename'])
                    if not original_path_to_embed:
                        flash('Original image file missing, please re-upload.', 'error')
                        context['original_filename'] = None
                        return render_template('index.html', **context)
                elif file and allowed_file(file.filename):
                    base_filename = secure_filename(file.filename)
                    original_filename_new = generate_filename(base_filename, "orig")
                    original_path_to_embed = os.path.join(app.config['UPLOAD_FOLDER'], original_filename_new)
                    file.save(original_path_to_embed)
                    context['original_filename'] = original_filename_new
                else:
                    flash('Invalid file type. Allowed types: png, jpg, jpeg, bmp, tiff', 'error')
                    return render_template('index.html', **context)
                img = Image.open(original_path_to_embed)
                width, height = img.size
                message = current_message_input
                method = request.form.get('watermark_method')
                if not message:
                    flash('Watermark message cannot be empty!', 'error')
                    return render_template('index.html', **context)
                if not method:
                    flash('Watermarking method not selected!', 'error')
                    return render_template('index.html', **context)
                binary_message = message_to_binary(message) + DELIMITER
                data_len = len(binary_message)
                if method == 'lsb':
                    max_capacity = width * height
                elif method == 'dct':
                    block_size = 8
                    max_capacity = (width // block_size) * (height // block_size)
                elif method == 'dwt':
                    coeffs = pywt.wavedec2(np.zeros((height, width)), wavelet='haar', level=1)
                    target_band = coeffs[1][0]
                    max_capacity = target_band.size
                else:
                    max_capacity = 0
                if data_len > max_capacity:
                    flash(f'Message too long for {method.upper()} method. Maximum capacity: {max_capacity} bits, but message requires {data_len} bits (including delimiter).', 'error')
                    return render_template('index.html', **context)
                image_array = image_to_array(original_path_to_embed)
                watermarked_array = None
                if method == 'lsb':
                    watermarked_array = embed_lsb(image_array, message)
                elif method == 'dct':
                    watermarked_array = embed_dct(image_array, message, strength=15)
                elif method == 'dwt':
                    watermarked_array = embed_dwt(image_array, message, strength=25)
                else:
                    flash(f'Unknown embedding method: {method}', 'error')
                    return render_template('index.html', **context)
                watermarked_filename_new = generate_filename(context['original_filename'], f"wm_{method}")
                save_image(watermarked_array, watermarked_filename_new)
                context['watermarked_filename'] = watermarked_filename_new
                context['attacked_filename'] = None
                context['extracted_message'] = None
                context['metrics'] = None
                context['original_message'] = message
                context['last_method'] = method
                flash(f'Watermark embedded using {method.upper()}.', 'success')
            elif action == 'attack':
                if not context['watermarked_filename']:
                    flash('No watermarked image available. Please embed a watermark first.', 'error')
                    return render_template('index.html', **context)
                watermarked_path = get_safe_path(context['watermarked_filename'])
                if not watermarked_path:
                    flash('Watermarked image file missing, please re-embed.', 'error')
                    context['watermarked_filename'] = None
                    return render_template('index.html', **context)
                attack_type = request.form.get('attack_type', 'none')
                watermarked_array = image_to_array(watermarked_path)
                attacked_array = watermarked_array
                if attack_type == 'jpeg':
                    quality = request.form.get('jpeg_quality', 75)
                    try:
                        quality = int(quality)
                        if not 1 <= quality <= 100:
                            raise ValueError("JPEG quality must be between 1 and 100.")
                    except ValueError as e:
                        flash(f"Invalid JPEG quality value: {str(e)}", 'error')
                        return render_template('index.html', **context)
                    attacked_array = attack_jpeg(watermarked_array, quality=quality)
                    attack_label = f"jpeg_q{quality}"
                elif attack_type == 'blur':
                    kernel_size = request.form.get('blur_kernel', 5)
                    try:
                        kernel_size = int(kernel_size)
                        if kernel_size < 1 or kernel_size % 2 == 0:
                             raise ValueError("Blur kernel size must be a positive odd number.")
                    except ValueError as e:
                        flash(f"Invalid blur kernel size: {str(e)}", 'error')
                        return render_template('index.html', **context)
                    attacked_array = attack_blur(watermarked_array, kernel_size=kernel_size)
                    attack_label = f"blur_k{kernel_size}"
                elif attack_type == 'noise':
                    amount = request.form.get('noise_amount', 0.05)
                    try:
                        amount = float(amount)
                        if not 0 <= amount <= 1:
                            raise ValueError("Noise amount must be between 0 and 1.")
                    except ValueError as e:
                        flash(f"Invalid noise amount: {str(e)}", 'error')
                        return render_template('index.html', **context)
                    attacked_array = attack_salt_pepper(watermarked_array, amount=amount)
                    attack_label = f"noise_a{amount}"
                elif attack_type == 'rotation':
                    angle = request.form.get('rotate_angle', 10)
                    try:
                        angle = float(angle)
                    except ValueError as e:
                        flash(f"Invalid rotation angle: {str(e)}", 'error')
                        return render_template('index.html', **context)
                    attacked_array = attack_rotate(watermarked_array, angle=angle)
                    attack_label = f"rotate_a{angle}"
                elif attack_type == 'translation':
                    dx = request.form.get('translate_dx', 10)
                    dy = request.form.get('translate_dy', 10)
                    try:
                        dx, dy = float(dx), float(dy)
                    except ValueError as e:
                        flash(f"Invalid translation values: {str(e)}", 'error')
                        return render_template('index.html', **context)
                    attacked_array = attack_translate(watermarked_array, dx=dx, dy=dy)
                    attack_label = f"translate_dx{dx}_dy{dy}"
                else:
                    attack_label = "noattack"
                if attack_type != 'none':
                    attacked_filename_new = generate_filename(context['watermarked_filename'], f"attacked_{attack_label}")
                    save_image(attacked_array, attacked_filename_new)
                    context['attacked_filename'] = attacked_filename_new
                    context['extracted_message'] = None
                    context['metrics'] = None
                    flash(f'Attack applied: {attack_type}.', 'success')
                else:
                    context['attacked_filename'] = None
                    context['extracted_message'] = None
                    context['metrics'] = None
                    flash('No attack applied.', 'info')
            elif action == 'extract':
                extract_method = request.form.get('extract_method')
                if not extract_method:
                    flash('Extraction method not selected!', 'error')
                    return render_template('index.html', **context)
                extract_image_path = None
                if 'extract_image_file' in request.files and request.files['extract_image_file'].filename != '':
                    extract_file = request.files['extract_image_file']
                    if extract_file and allowed_file(extract_file.filename):
                        base_filename = secure_filename(extract_file.filename)
                        extract_filename_new = generate_filename(base_filename, "extract")
                        extract_image_path = os.path.join(app.config['UPLOAD_FOLDER'], extract_filename_new)
                        extract_file.save(extract_image_path)
                    else:
                        flash('Invalid file type for extraction. Allowed types: png, jpg, jpeg, bmp, tiff', 'error')
                        return render_template('index.html', **context)
                else:
                    if context['attacked_filename']:
                        extract_image_path = get_safe_path(context['attacked_filename'])
                    elif context['watermarked_filename']:
                        extract_image_path = get_safe_path(context['watermarked_filename'])
                    else:
                        flash('No watermarked or attacked image available for extraction.', 'error')
                        return render_template('index.html', **context)
                if not extract_image_path:
                    flash('Image file for extraction is missing.', 'error')
                    return render_template('index.html', **context)
                context['corruption_detected'] = False # Initialize flag
                try:
                    logging.debug(f"Starting extraction with method: {extract_method}, image path: {extract_image_path}")
                    watermarked_array = image_to_array(extract_image_path)
                    extracted_message = None
                    if extract_method == 'lsb':
                        extracted_message = extract_lsb(watermarked_array)
                    elif extract_method == 'dct':
                        extracted_message = extract_dct(watermarked_array)
                    elif extract_method == 'dwt':
                        extracted_message = extract_dwt(watermarked_array)
                    else:
                        flash(f'Unknown extraction method: {extract_method}', 'error')
                        return render_template('index.html', **context)
                    # ---> ADD THIS CHECK <---
                    if isinstance(extracted_message, str) and (extracted_message.startswith("[Error:") or extracted_message.startswith("[Warning:")):
                        context['corruption_detected'] = True
                        flash(f'Extraction completed but corruption detected: {extracted_message}', 'warning') # Keep flash message informative
                        logging.warning(f"Corruption detected during extraction ({extract_method}): {extracted_message}")
                    elif extracted_message is None:
                         flash(f'Extraction failed unexpectedly for method {extract_method.upper()}.', 'error')
                         extracted_message = "[Internal Error: Extraction returned None]" # Provide a more specific internal error
                         context['corruption_detected'] = True # Also flag this as corruption/failure
                         logging.error(f"Extraction returned None for method {extract_method}")
                    else:
                         flash(f'Watermark extracted using {extract_method.upper()}.', 'success')
                    context['extracted_message'] = extracted_message # Store the raw message (or error) for metrics/logging
                    logging.info(f"Extraction result ({extract_method}): {extracted_message}")
                except ValueError as e:
                    # ... existing exception handling ...
                    context['extracted_message'] = f"[Error: Processing failed - {str(e)}]"
                    context['corruption_detected'] = True # Flag value errors during processing too
                    flash(f"Extraction processing failed: {str(e)}", 'error')
                    logging.error(f"ValueError during extraction with {extract_method}: {str(e)}")
                except Exception as e:
                    # ... existing exception handling ...
                    context['extracted_message'] = f"[Error: Unexpected error - {str(e)}]"
                    context['corruption_detected'] = True # Flag other unexpected errors too
                    flash(f"Unexpected error during extraction: {str(e)}", 'error')
                    logging.error(f"Unexpected error during extraction with {extract_method}: {str(e)}")
                    logging.error(traceback.format_exc())
                original_path = get_safe_path(context['original_filename'])
                target_path = extract_image_path
                original_msg_for_metrics = context.get('original_message')
                if original_path and target_path:
                    metrics = calculate_metrics(
                        original_path,
                        target_path,
                        original_msg_for_metrics,
                        context['extracted_message'] # Use stored extracted message
                    )
                    context['metrics'] = metrics
                else:
                    context['metrics'] = {"psnr": "N/A", "ssim": "N/A", "ber": "N/A", "nc": "N/A"}
                    if not original_path:
                        context['metrics']['psnr'] = context['metrics']['ssim'] = "Orig. Missing"
                    if original_msg_for_metrics is None:
                         context['metrics']['ber'] = context['metrics']['nc'] = "Orig. Msg Missing"
                    elif context['corruption_detected']: # Check the flag here
                         context['metrics']['ber'] = context['metrics']['nc'] = "Extraction Failed"
            else:
                flash('Unknown action.', 'error')
        except ValueError as e:
            flash(f"Processing Error: {str(e)}", 'error')
            logging.error(f"ValueError during action '{action}': {str(e)}")
        except Exception as e:
            flash("An unexpected error occurred. Please try again.", 'error')
            logging.error(f"Unexpected Error during action '{action}': {str(e)}")
            logging.error(traceback.format_exc())
        context['secret_message_input'] = request.form.get('secret_message', '')
        return render_template('index.html', **context)
    context['secret_message_input'] = ''
    return render_template('index.html', **context)
if __name__ == '__main__':
    app.run(debug=True)