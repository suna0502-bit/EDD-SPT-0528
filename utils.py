import os
from PIL import Image, ImageDraw, ImageFont

def get_font(size=18):
    """Try to load a standard Windows font, or fall back to default."""
    font_paths = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\tahoma.ttf",
        "arial.ttf",
    ]
    for path in font_paths:
        try:
            if os.path.exists(path) or path == "arial.ttf":
                return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()

def draw_table_image(filename, tasks, noise=False):
    """Draws a table image containing tasks and saves it."""
    # Table dimensions and layout
    width, height = 900, 650
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    
    # Fonts
    header_font = get_font(22)
    body_font = get_font(18)
    title_font = get_font(26)
    
    # Draw Title
    title_text = "OHT Dispatching Job Sheet (OHT 派工搬運單)"
    draw.text((30, 20), title_text, fill="black", font=title_font)
    
    # Table columns config
    cols = [
        {"name": "Task ID", "x": 50, "w": 120},
        {"name": "Lot ID", "x": 170, "w": 120},
        {"name": "Ready Time", "x": 290, "w": 150},
        {"name": "Process Time", "x": 440, "w": 150},
        {"name": "Due Date", "x": 590, "w": 150},
    ]
    
    y_start = 80
    row_height = 40
    
    # Draw Table Header Background
    draw.rectangle([50, y_start, 800, y_start + row_height], fill="#e2e8f0")
    
    # Draw Header Columns Text
    for col in cols:
        draw.text((col["x"] + 10, y_start + 8), col["name"], fill="black", font=header_font)
        
    # Draw Job Rows
    current_y = y_start + row_height
    for i, task in enumerate(tasks):
        # Zebra striping background
        bg_color = "white" if i % 2 == 0 else "#f8fafc"
        draw.rectangle([50, current_y, 800, current_y + row_height], fill=bg_color)
        
        # Write task values
        draw.text((cols[0]["x"] + 15, current_y + 8), task[0], fill="black", font=body_font) # Task ID (T1, T2...)
        draw.text((cols[1]["x"] + 15, current_y + 8), task[1], fill="black", font=body_font) # Lot ID (L1, L2...)
        
        # In noisy mode, let's mess up some rows (T3 and T8) by omitting numbers or adding text
        if noise and i == 2:  # Row index 2: T3
            # Write unparseable text or leave it blank
            draw.text((cols[2]["x"] + 15, current_y + 8), "N/A", fill="gray", font=body_font)
            draw.text((cols[3]["x"] + 15, current_y + 8), "ERR", fill="red", font=body_font)
            draw.text((cols[4]["x"] + 15, current_y + 8), "---", fill="gray", font=body_font)
        elif noise and i == 7:  # Row index 7: T8
            # Incomplete values: only ready time and process time, missing due_date
            draw.text((cols[2]["x"] + 15, current_y + 8), str(task[2]), fill="black", font=body_font)
            draw.text((cols[3]["x"] + 15, current_y + 8), str(task[3]), fill="black", font=body_font)
            draw.text((cols[4]["x"] + 15, current_y + 8), "Lost", fill="gray", font=body_font)
        else:
            # Standard numbers
            draw.text((cols[2]["x"] + 15, current_y + 8), str(task[2]), fill="black", font=body_font)
            draw.text((cols[3]["x"] + 15, current_y + 8), str(task[3]), fill="black", font=body_font)
            draw.text((cols[4]["x"] + 15, current_y + 8), str(task[4]), fill="black", font=body_font)
            
        current_y += row_height
        
    # Draw Outer Border & Grid Lines
    total_height = current_y - y_start
    draw.rectangle([50, y_start, 800, current_y], outline="black", width=2)
    # Horizontal grid lines
    for y in range(y_start + row_height, current_y, row_height):
        draw.line([(50, y), (800, y)], fill="black", width=1)
    # Vertical grid lines
    for col in cols[1:]:
        draw.line([(col["x"], y_start), (col["x"], current_y)], fill="black", width=1)
        
    # Inject watermarks or background reflection if noise=True
    if noise:
        # Draw watermarks
        watermark_font = get_font(40)
        draw.text((150, 200), "DRAFT - FOR REFERENCE ONLY", fill="#fee2e2", font=watermark_font)
        draw.text((200, 400), "CONFIDENTIAL  CONFIDENTIAL", fill="#fee2e2", font=watermark_font)
        # Draw some reflection/smudge blocks (light gray lines or ellipses)
        draw.ellipse([250, 150, 500, 280], outline="#cbd5e1", width=5)
        # Add random salt-and-pepper noise dots
        import random
        for _ in range(300):
            rx = random.randint(50, 800)
            ry = random.randint(80, current_y)
            draw.point((rx, ry), fill="gray")
            
    # Save the file
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    image.save(filename)
    print(f"Saved mock table to {filename}")

def generate_mock_data():
    """Generates standard test task sets."""
    # Format: [Task ID, Lot ID, Ready, Process, Due]
    return [
        ["T1", "L1", 0, 5, 15],
        ["T2", "L2", 2, 8, 20],
        ["T3", "L3", 4, 6, 12],
        ["T4", "L4", 10, 4, 18],
        ["T5", "L5", 12, 7, 30],
        ["T6", "L6", 15, 5, 25],
        ["T7", "L7", 18, 9, 40],
        ["T8", "L8", 20, 3, 22],
        ["T9", "L9", 25, 6, 35],
        ["T10", "L10", 30, 8, 50]
    ]

def setup_test_images(target_dir):
    """Sets up the happy and noisy path images in the target directory."""
    happy_file = os.path.join(target_dir, "happy_path.png")
    noisy_file = os.path.join(target_dir, "noisy_path.png")
    
    tasks = generate_mock_data()
    draw_table_image(happy_file, tasks, noise=False)
    draw_table_image(noisy_file, tasks, noise=True)

if __name__ == "__main__":
    # Test generation in local dir
    setup_test_images("./images")
