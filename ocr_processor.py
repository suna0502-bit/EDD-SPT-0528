import os
import re
import tempfile
import pytesseract
from PIL import Image, ImageEnhance

# FIX: Force tempfile to use a safe ASCII path to avoid Tesseract crash on Windows paths with Chinese chars
SAFE_TEMP_DIR = r"C:\OHT_Temp"
os.makedirs(SAFE_TEMP_DIR, exist_ok=True)
tempfile.tempdir = SAFE_TEMP_DIR

def preprocess_image(image_path):
    """
    Applies Pillow-based preprocessing to optimize OCR accuracy.
    Upscales the image to thicken thin fonts, then enhances contrast/sharpness.
    """
    img = Image.open(image_path).convert('L')
    
    # 1. Upscale 3x to dramatically improve OCR on thin fonts
    img = img.resize((img.width * 3, img.height * 3), Image.Resampling.LANCZOS)
    
    # 2. Enhance Contrast and Sharpness
    img = ImageEnhance.Contrast(img).enhance(2.0)
    img = ImageEnhance.Sharpness(img).enhance(2.0)
    
    # 3. Thresholding
    img = img.point(lambda p: 255 if p > 140 else 0)
    
    return img

def parse_ocr_text(text):
    """
    Parses OCR text line-by-line using regular expressions.
    Filters valid rows and ignores incomplete ones (Poka-Yoke).
    """
    lines = text.split('\n')
    valid_tasks = []
    
    # Ultimate Robust Regex:
    # 1. Matches T (or 7,Y,1,I,l) + digits (Task ID)
    # 2. Matches L (or 1,I,l) + digits (Lot ID)
    # 3. Uses .*? to skip any garbage or text
    # 4. Matches the LAST THREE numbers on the line using end anchoring $
    # 5. Allows letter O, o, D to be misread as digits
    pattern = re.compile(r'([T7Y1Il]\s*[0-9OoD]+).*?([L1Il]\s*[0-9OoD]+).*?(?<!\d)([0-9OoD]+)[^0-9OoD]+([0-9OoD]+)[^0-9OoD]+([0-9OoD]+)[^0-9OoD]*$', re.IGNORECASE)
    
    def clean_num(s):
        # Fix common OCR mistakes for numbers
        return int(s.upper().replace('O', '0').replace('D', '5'))
        
    def clean_id(s, prefix):
        s = s.upper().replace('O', '0').replace('D', '5')
        digits = re.sub(r'\D', '', s)
        return prefix + digits

    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        match = pattern.search(line)
        if match:
            try:
                task_id = clean_id(match.group(1), 'T')
                lot_id = clean_id(match.group(2), 'L')
                ready_time = clean_num(match.group(3))
                process_time = clean_num(match.group(4))
                due_date = clean_num(match.group(5))
                
                valid_tasks.append({
                    "task_id": task_id,
                    "lot_id": lot_id,
                    "ready_time": ready_time,
                    "process_time": process_time,
                    "due_date": due_date
                })
            except ValueError:
                continue
                
    # Sort by Task ID numerically (e.g. T1, T2...)
    def get_task_num(t):
        match = re.search(r'\d+', t["task_id"])
        return int(match.group()) if match else 999999
        
    valid_tasks.sort(key=get_task_num)
    
    return valid_tasks

def scan_image_for_tasks(image_path, tesseract_cmd=None):
    """
    Preprocesses the image, executes Tesseract OCR, and parses the task sheet.
    
    Returns:
    tuple: (list of dict, str) -> (parsed tasks list, raw OCR text)
    """
    # Configure custom Tesseract binary command if provided and exists
    if tesseract_cmd and os.path.exists(tesseract_cmd):
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
    
    # Preprocess
    processed_img = preprocess_image(image_path)
    
    # Perform OCR
    try:
        # lang='eng+chi_tra' to capture English and traditional Chinese characters.
        # PSM 6 forces Tesseract to read line-by-line across wide column gaps (crucial for tables).
        ocr_text = pytesseract.image_to_string(processed_img, lang='eng+chi_tra', config='--psm 6')
    except UnicodeDecodeError:
        # If Tesseract outputs a Big5 error message (e.g., missing language pack), pytesseract crashes
        raise Exception("編碼解析失敗：請確認您已正確安裝繁體中文包 (chi_tra.traineddata)，且未被防毒軟體阻擋。")
    
    # Parse tasks
    tasks = parse_ocr_text(ocr_text)
    
    return tasks, ocr_text
