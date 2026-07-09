# Image Watermarking Tool

This is a web-based application built with Flask that allows you to embed watermarks into images using different methods (LSB, DCT, DWT), apply various attacks to the watermarked images, and extract the watermark. The tool also provides quality metrics such as PSNR, SSIM, BER, and NC to evaluate the watermarking process.

## Prerequisites

Before you begin, ensure you have the following installed on your Windows machine:

- **Python 3.x**: Download and install it from [python.org](https://www.python.org/downloads/windows/). During installation, check the box to "Add Python to PATH."
- **pip**: This comes with Python and is used to install dependencies.
- **Virtual Environment (optional but recommended)**: Helps manage project dependencies separately.
- **Code Editor (optional)**: Something like [Visual Studio Code](https://code.visualstudio.com/download) is recommended for editing code.

## Installation

Follow these steps to set up the project on your Windows machine:

1. **Clone the Repository**:
   - Download the project files to your computer. If you're using Git, open Command Prompt and run:
     ```
     git clone <repository-url>
     ```
     Replace `<repository-url>` with the actual URL if available. Otherwise, unzip the project folder if you received it as an archive.

2. **Navigate to the Project Directory**:
   - Open Command Prompt and change to the project directory:
     ```
     cd path\to\your\project\folder
     ```
     Replace `path\to\your\project\folder` with the actual path where you saved the project.

3. **Set Up a Virtual Environment (Optional)**:
   - Create a virtual environment:
     ```
     python -m venv venv
     ```
   - Activate it:
     ```
     venv\Scripts\activate
     ```
     After activation, your Command Prompt should show `(venv)` at the start of the line.

4. **Install Dependencies**:
   - Ensure you're in the project directory (and the virtual environment is active if you used one).
   - Run:
     ```
     pip install -r requirements.txt
     ```
     This installs all required Python libraries (e.g., Flask, Pillow, numpy, opencv-python, pywavelets, scikit-image). If `requirements.txt` is missing or incomplete, you may need to install these manually:
     ```
     pip install flask pillow numpy opencv-python pywavelets scikit-image
     ```

5. **Upload Folder**:
   - The application automatically creates an `uploads` folder in the project directory to store images when you run it. No manual creation is needed.

## Running the Application

To start the application:

1. **Activate Virtual Environment (if used)**:
   - If you set up a virtual environment, activate it again:
     ```
     venv\Scripts\activate
     ```

2. **Start the Flask Server**:
   - Run:
     ```
     python app.py
     ```
   - You should see output like this, indicating the server is running:
     ```
     Starting Flask App...
     Upload folder: C:\path\to\your\project\uploads
     Allowed extensions: {'png', 'jpg', 'jpeg', 'bmp', 'tiff'}
     Secret key set.
     Go to http://127.0.0.1:5000 (or the address provided)
     * Serving Flask app 'app' (lazy loading)
     * Environment: production
       WARNING: This is a development server. Do not use it in a production deployment.
       Use a production WSGI server instead.
     * Debug mode: on
     * Running on http://0.0.0.0:5000/ (Press CTRL+C to quit)
     ```

3. **Access the Application**:
   - Open your web browser and go to:
     ```
     http://127.0.0.1:5000
     ```
   - The Image Watermarking Tool interface should load.

## Usage

Here’s how to use the tool once it’s running:

1. **Embed Watermark**:
   - Upload an image (PNG, JPG, JPEG, BMP, or TIFF) or use the current one if already uploaded.
   - Enter your watermark message in the text box.
   - Choose a watermarking method:
     - **LSB**: Least Significant Bit (reliable blind method).
     - **DCT**: Discrete Cosine Transform (experimental blind attempt).
     - **DWT**: Discrete Wavelet Transform (experimental blind attempt).
   - Click **"Embed Watermark"**.

2. **Apply Attack**:
   - Select an attack type:
     - **None**: No attack.
     - **JPEG Compression**: Adjust quality (1-100%).
     - **Blurring**: Set kernel size (e.g., 5).
     - **Salt & Pepper**: Set noise amount (0-1).
     - **Rotation**: Set angle in degrees.
     - **Translation**: Set X and Y pixel shifts.
   - Click **"Apply Attack"**. (Note: You must embed a watermark first.)

3. **Extract Watermark**:
   - Optionally upload a watermarked image, or use the one from the current session (attacked or watermarked).
   - Select the extraction method that matches how the watermark was embedded (LSB, DCT, or DWT).
   - Click **"Extract Watermark"**.

4. **View Results**:
   - See the extracted message and quality metrics:
     - **PSNR**: Peak Signal-to-Noise Ratio (if original image is available).
     - **SSIM**: Structural Similarity Index (if original image is available).
     - **BER**: Bit Error Rate (if original message is available).
     - **NC**: Normalized Correlation (not currently implemented).

## Troubleshooting

If you run into issues, try these fixes:

- **ModuleNotFoundError**:
  - Cause: A required library isn’t installed.
  - Fix: Run `pip install -r requirements.txt` again, or install missing packages manually (e.g., `pip install flask`).

- **FileNotFoundError**:
  - Cause: The `uploads` folder or images are missing.
  - Fix: Ensure the application has created the `uploads` folder after running `app.py`. If images are missing, re-upload them.

- **Permission Denied**:
  - Cause: No write access to the project directory.
  - Fix: Run Command Prompt as Administrator, or move the project to a folder where you have permissions (e.g., `C:\Users\YourName\Projects`).

- **Server Not Starting**:
  - Cause: Port 5000 might be in use.
  - Fix: Edit `app.py`, change `app.run(debug=True, host='0.0.0.0')` to `app.run(debug=True, port=5001)`, and access `http://127.0.0.1:5001` instead.

## Contributing

If you’d like to help improve the project:
- Fork the repository (if hosted online).
- Make your changes.
- Submit a pull request with your updates.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details. (Note: If no `LICENSE` file exists, you may need to add one or clarify the licensing terms with the project owner.)
Adding this line from the CLI to test modification
