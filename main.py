import os
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk

# Import local modules
import utils
import ocr_processor
import scheduler

CONFIG_FILE = "config.json"

class OHTSchedulerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("OHT Intelligent Dispatching Scheduler (OHT 智慧派工排程系統)")
        self.root.geometry("1200x750")
        self.root.minsize(1000, 650)
        
        # Application State
        self.tesseract_cmd = ""
        self.scanned_tasks = []
        self.scanned_image_path = ""
        self.image_preview_ref = None # Keep reference for garbage collection
        
        # Load config
        self.load_config()
        
        # Auto-create directories on startup (Poka-Yoke Mod A)
        self.images_dir = "./images"
        os.makedirs(self.images_dir, exist_ok=True)
        
        # Configure Premium Styles
        self.setup_styles()
        
        # Create UI Layout
        self.create_widgets()
        
        # Refresh the images list initially
        self.refresh_images_list()
        
        # Check if there are no images initially and update status
        self.update_status("系統初始化成功。請選擇或載入表格圖片。")

    def setup_styles(self):
        """Sets up custom ttk styling for a premium dark slate aesthetic."""
        self.bg_main = "#1e293b"      # Deep Slate Gray
        self.bg_card = "#0f172a"      # Dark Charcoal
        self.bg_panel = "#334155"     # Muted Steel Blue
        self.fg_light = "#f8fafc"     # Soft White
        self.fg_muted = "#94a3b8"     # Secondary Gray
        self.color_accent = "#3b82f6"  # Electric Blue
        self.color_tardy = "#ef4444"   # Vivid Tardy Red
        self.color_ok = "#10b981"      # Emerald Green
        
        self.root.configure(bg=self.bg_main)
        
        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # Configure frames and layouts
        self.style.configure("TFrame", background=self.bg_main)
        self.style.configure("Card.TFrame", background=self.bg_card)
        self.style.configure("Panel.TFrame", background=self.bg_panel)
        
        # Labels
        self.style.configure("TLabel", background=self.bg_main, foreground=self.fg_light, font=("Segoe UI", 10))
        self.style.configure("Card.TLabel", background=self.bg_card, foreground=self.fg_light, font=("Segoe UI", 10))
        self.style.configure("Panel.TLabel", background=self.bg_panel, foreground=self.fg_light, font=("Segoe UI", 10))
        
        self.style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"), foreground=self.color_accent, background=self.bg_main)
        self.style.configure("Subtitle.TLabel", font=("Segoe UI", 10, "italic"), foreground=self.fg_muted, background=self.bg_main)
        self.style.configure("Section.TLabel", font=("Segoe UI", 12, "bold"), foreground=self.fg_light, background=self.bg_card)
        self.style.configure("PanelSection.TLabel", font=("Segoe UI", 11, "bold"), foreground=self.fg_light, background=self.bg_panel)
        
        # Buttons
        self.style.configure("TButton", font=("Segoe UI", 10, "bold"), borderwidth=0, padding=8)
        self.style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), background=self.color_accent, foreground="#ffffff")
        self.style.map("Accent.TButton", background=[("active", "#2563eb")])
        
        self.style.configure("Action.TButton", font=("Segoe UI", 11, "bold"), background=self.color_ok, foreground="#ffffff")
        self.style.map("Action.TButton", background=[("active", "#059669")])
        
        # Combobox
        self.style.configure("TCombobox", fieldbackground=self.bg_card, background=self.bg_panel, foreground="black")
        
        # Treeview
        self.style.configure("Treeview", 
                             background=self.bg_card, 
                             fieldbackground=self.bg_card, 
                             foreground=self.fg_light, 
                             rowheight=28,
                             font=("Segoe UI", 10))
        self.style.configure("Treeview.Heading", 
                             background="#1e293b", 
                             foreground=self.fg_light, 
                             font=("Segoe UI", 10, "bold"),
                             borderwidth=1)
        self.style.map("Treeview", 
                       background=[("selected", self.color_accent)], 
                       foreground=[("selected", "#ffffff")])

    def create_widgets(self):
        """Creates and grid-packs all components of the UI."""
        # Top Title Bar
        title_frame = ttk.Frame(self.root)
        title_frame.pack(fill="x", padx=20, pady=15)
        
        title_lbl = ttk.Label(title_frame, text="OHT Intelligent Dispatching Scheduler", style="Title.TLabel")
        title_lbl.pack(anchor="w")
        sub_lbl = ttk.Label(title_frame, text="基於 OCR 表格辨識與 EDD 派車法則之智慧派工系統 (3 OHTs)", style="Subtitle.TLabel")
        sub_lbl.pack(anchor="w")
        
        # Main Work Body Frame (Split into Left Panel and Right Panel)
        body_frame = ttk.Frame(self.root)
        body_frame.pack(fill="both", expand=True, padx=20, pady=5)
        
        # --- LEFT PANEL: Settings & File Ingestion ---
        left_panel = ttk.Frame(body_frame, style="Card.TFrame", width=420)
        left_panel.pack(side="left", fill="both", padx=(0, 10), pady=0)
        left_panel.pack_propagate(False)
        
        # Pad internal items in left card
        left_content = ttk.Frame(left_panel, style="Card.TFrame")
        left_content.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Section A: OCR Configuration
        cfg_lbl = ttk.Label(left_content, text="⚙️ 辨識引擎設定 (OCR Setup)", style="Section.TLabel")
        cfg_lbl.pack(anchor="w", pady=(0, 10))
        
        # Sub-panel for settings
        cfg_panel = ttk.Frame(left_content, style="Panel.TFrame")
        cfg_panel.pack(fill="x", pady=(0, 15))
        
        path_lbl = ttk.Label(cfg_panel, text="Tesseract.exe 執行檔路徑:", style="Panel.TLabel")
        path_lbl.pack(anchor="w", padx=10, pady=(8, 2))
        
        path_row = ttk.Frame(cfg_panel, style="Panel.TFrame")
        path_row.pack(fill="x", padx=10, pady=(0, 8))
        
        self.path_entry = ttk.Entry(path_row, font=("Segoe UI", 9))
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.path_entry.insert(0, self.tesseract_cmd)
        
        browse_btn = ttk.Button(path_row, text="瀏覽...", style="Accent.TButton", command=self.browse_tesseract)
        browse_btn.pack(side="right")
        
        # Section B: Image File Scanner
        img_sec_lbl = ttk.Label(left_content, text="📂 影像輸入防呆 (Image Ingestion)", style="Section.TLabel")
        img_sec_lbl.pack(anchor="w", pady=(0, 10))
        
        # Selection widgets
        sel_row = ttk.Frame(left_content, style="Card.TFrame")
        sel_row.pack(fill="x", pady=(0, 10))
        
        sel_lbl = ttk.Label(sel_row, text="選擇表格圖片:", style="Card.TLabel")
        sel_lbl.pack(side="left", padx=(0, 5))
        
        self.img_combobox = ttk.Combobox(sel_row, state="readonly", font=("Segoe UI", 10))
        self.img_combobox.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.img_combobox.bind("<<ComboboxSelected>>", self.on_image_selected)
        
        refresh_btn = ttk.Button(sel_row, text="↻", width=3, style="Accent.TButton", command=self.refresh_images_list)
        refresh_btn.pack(side="right")
        
        # Helper Test Buttons Card
        test_gen_row = ttk.Frame(left_content, style="Card.TFrame")
        test_gen_row.pack(fill="x", pady=(0, 10))
        
        gen_btn = ttk.Button(test_gen_row, text="🎨 產生測試範例", style="Accent.TButton", command=self.generate_test_images)
        gen_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        import_btn = ttk.Button(test_gen_row, text="➕ 匯入自訂圖片", style="Action.TButton", command=self.import_custom_image)
        import_btn.pack(side="right", fill="x", expand=True)
        
        # Image Preview Area
        prev_lbl = ttk.Label(left_content, text="🔍 圖片預覽 (Image Preview):", style="Card.TLabel")
        prev_lbl.pack(anchor="w", pady=(5, 5))
        
        self.preview_canvas = tk.Canvas(left_content, bg="#1e293b", highlightthickness=1, highlightbackground=self.fg_muted, height=220)
        self.preview_canvas.pack(fill="both", expand=True, pady=(0, 15))
        
        # Scan Actions
        scan_action_row = ttk.Frame(left_content, style="Card.TFrame")
        scan_action_row.pack(fill="x", pady=(0, 5))
        
        self.scan_btn = ttk.Button(scan_action_row, text="📷 讀取影像", style="Action.TButton", command=self.scan_image)
        self.scan_btn.pack(side="left", fill="x", expand=True, padx=(0, 2), ipady=5)
        
        self.import_doc_btn = ttk.Button(scan_action_row, text="📁 Excel/Txt", style="Accent.TButton", command=self.import_document)
        self.import_doc_btn.pack(side="left", fill="x", expand=True, padx=(2, 2), ipady=5)
        
        self.manual_btn = ttk.Button(scan_action_row, text="📝 手動貼上", style="Accent.TButton", command=self.open_manual_input)
        self.manual_btn.pack(side="left", fill="x", expand=True, padx=(2, 0), ipady=5)
        
        # --- RIGHT PANEL: Scheduling Results & Outputs ---
        right_panel = ttk.Frame(body_frame, style="Card.TFrame")
        right_panel.pack(side="right", fill="both", expand=True, padx=(10, 0), pady=0)
        
        right_content = ttk.Frame(right_panel, style="Card.TFrame")
        right_content.pack(fill="both", expand=True, padx=15, pady=15)
        
        res_sec_lbl = ttk.Label(right_content, text="📊 排程運算與指派結果 (Scheduling Results)", style="Section.TLabel")
        res_sec_lbl.pack(anchor="w", pady=(0, 10))
        
        # Table Scroll Frame
        tbl_frame = ttk.Frame(right_content, style="Card.TFrame")
        tbl_frame.pack(fill="both", expand=True)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tbl_frame, orient="vertical")
        hsb = ttk.Scrollbar(tbl_frame, orient="horizontal")
        
        # Treeview setup (8 columns)
        cols = ("task", "lot", "oht", "start", "duration", "end", "due", "tardiness")
        self.tree = ttk.Treeview(tbl_frame, columns=cols, show="headings", selectmode="browse",
                                 yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)
        
        # Define Columns
        self.tree.heading("task", text="任務 (Task)")
        self.tree.heading("lot", text="Lot ID")
        self.tree.heading("oht", text="負責設備 (OHT)")
        self.tree.heading("start", text="開始時間")
        self.tree.heading("duration", text="搬運時間")
        self.tree.heading("end", text="實際結束")
        self.tree.heading("due", text="需求時間")
        self.tree.heading("tardiness", text="延遲時間 (Tardiness)")
        
        # Column Widths and Alignments
        self.tree.column("task", width=80, anchor="center")
        self.tree.column("lot", width=80, anchor="center")
        self.tree.column("oht", width=110, anchor="center")
        self.tree.column("start", width=80, anchor="center")
        self.tree.column("duration", width=80, anchor="center")
        self.tree.column("end", width=80, anchor="center")
        self.tree.column("due", width=80, anchor="center")
        self.tree.column("tardiness", width=140, anchor="center")
        
        # Pack elements in table frame
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        
        # Set colors for late rows in treeview tags
        self.tree.tag_configure("late", foreground=self.color_tardy, font=("Segoe UI", 10, "bold"))
        self.tree.tag_configure("normal", foreground=self.fg_light)
        self.tree.tag_configure("even", background="#111827")
        self.tree.tag_configure("odd", background=self.bg_card)
        self.tree.tag_configure("separator", background="#334155", foreground="#ffffff", font=("Segoe UI", 10, "bold"))
        
        # Footer Action and Card Summaries
        footer_frame = ttk.Frame(right_content, style="Card.TFrame")
        footer_frame.pack(fill="x", pady=(15, 0))
        
        # OHT count input
        oht_frame = ttk.Frame(footer_frame)
        oht_frame.pack(side="left", padx=(0, 10))
        
        ttk.Label(oht_frame, text="OHT 數量:", foreground=self.fg_light, font=("Segoe UI", 10)).pack(side="left", padx=(0, 5))
        self.oht_count_var = tk.IntVar(value=3)
        oht_spinbox = ttk.Spinbox(oht_frame, from_=1, to=99, textvariable=self.oht_count_var, width=4, font=("Segoe UI", 11, "bold"))
        oht_spinbox.pack(side="left")
        
        # Action Buttons on the left of footer
        self.edd_btn = ttk.Button(footer_frame, text="⚡ 執行 EDD 運算", style="Action.TButton", command=lambda: self.calculate_scheduling("EDD"))
        self.edd_btn.pack(side="left", ipady=8, ipadx=5, padx=(0, 5))
        
        self.spt_btn = ttk.Button(footer_frame, text="⚡ 執行 SPT 運算", style="Action.TButton", command=lambda: self.calculate_scheduling("SPT"))
        self.spt_btn.pack(side="left", ipady=8, ipadx=5)
        
        self.both_btn = ttk.Button(footer_frame, text="⚔️ 執行雙法則比較", style="Accent.TButton", command=lambda: self.calculate_scheduling("BOTH"))
        self.both_btn.pack(side="left", ipady=8, ipadx=5, padx=(5, 0))
        
        self.export_btn = ttk.Button(footer_frame, text="💾 匯出 Excel", style="Action.TButton", command=self.export_to_excel)
        self.export_btn.pack(side="left", ipady=8, ipadx=5, padx=(5, 0))
        
        # Summary Card on the right of footer
        self.summary_card = ttk.Frame(footer_frame, style="Panel.TFrame")
        self.summary_card.pack(side="right", fill="y", ipadx=15, ipady=5)
        
        self.summary_lbl = ttk.Label(self.summary_card, text="總延遲時間 (Total Tardiness):", style="Panel.TLabel")
        self.summary_lbl.pack(side="left", padx=(10, 5))
        
        self.tardiness_val_lbl = tk.Label(self.summary_card, text="--", font=("Segoe UI", 16, "bold"), bg=self.bg_panel, fg=self.fg_light)
        self.tardiness_val_lbl.pack(side="left", padx=10)
        
        # Bottom Status Bar
        self.status_bar = tk.Label(self.root, text="", bd=1, relief="sunken", anchor="w",
                                   bg=self.bg_card, fg=self.fg_muted, font=("Segoe UI", 9), padx=10, pady=5)
        self.status_bar.pack(side="bottom", fill="x")

    # --- Business Logic & Callbacks ---
    
    def load_config(self):
        """Loads Tesseract-OCR path config from local config.json."""
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    self.tesseract_cmd = config.get("tesseract_cmd", "")
            except Exception:
                self.tesseract_cmd = ""
        else:
            # Check default system PATH by checking if standard installation exists
            standard_paths = [
                r"C:\Program Files\Tesseract-OCR\tesseract.exe",
                r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"
            ]
            for p in standard_paths:
                if os.path.exists(p):
                    self.tesseract_cmd = p
                    break

    def save_config(self):
        """Saves current Tesseract-OCR path to local config.json."""
        self.tesseract_cmd = self.path_entry.get().strip()
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump({"tesseract_cmd": self.tesseract_cmd}, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving config: {e}")

    def browse_tesseract(self):
        """Opens a filedialog to select the tesseract executable."""
        filename = filedialog.askopenfilename(
            title="選擇 Tesseract-OCR 執行檔 (tesseract.exe)",
            filetypes=[("Executable Files", "*.exe"), ("All Files", "*.*")]
        )
        if filename:
            self.path_entry.delete(0, "end")
            self.path_entry.insert(0, filename)
            self.save_config()
            self.update_status(f"已更新 Tesseract 路徑: {filename}")

    def refresh_images_list(self):
        """Reads images folder and populates the combobox dropdown (Poka-Yoke Mod A)."""
        if not os.path.exists(self.images_dir):
            os.makedirs(self.images_dir, exist_ok=True)
            
        files = os.listdir(self.images_dir)
        valid_extensions = ('.png', '.jpg', '.jpeg')
        image_files = [f for f in files if f.lower().endswith(valid_extensions)]
        
        self.img_combobox["values"] = image_files
        
        if image_files:
            self.img_combobox.current(0)
            self.on_image_selected(None)
            self.update_status(f"找到 {len(image_files)} 張格式符合的圖片。")
        else:
            self.img_combobox.set("")
            self.clear_preview()
            self.update_status("影像資料夾為空。請放入圖片或點選『產生測試範例圖片』。")

    def on_image_selected(self, event):
        """Fires when combobox image selection changes. Updates the preview window."""
        selected_file = self.img_combobox.get()
        if not selected_file:
            return
            
        full_path = os.path.join(self.images_dir, selected_file)
        self.scanned_image_path = full_path
        self.display_image_preview(full_path)

    def display_image_preview(self, filepath):
        """Renders scaled image inside Tkinter Canvas while keeping aspect ratio."""
        try:
            img = Image.open(filepath)
            
            # Canvas width and height
            c_width = self.preview_canvas.winfo_width()
            c_height = self.preview_canvas.winfo_height()
            
            # Fallback if canvas is not yet fully drawn
            if c_width < 10: c_width = 380
            if c_height < 10: c_height = 220
            
            # Scale image preserving aspect ratio
            img_w, img_h = img.size
            ratio = min(c_width / img_w, c_height / img_h)
            new_w = int(img_w * ratio)
            new_h = int(img_h * ratio)
            
            img_resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img_resized)
            
            # Store reference to prevent garbage collection
            self.image_preview_ref = photo
            
            self.preview_canvas.delete("all")
            # Draw at center
            self.preview_canvas.create_image(c_width // 2, c_height // 2, anchor="center", image=photo)
        except Exception as e:
            self.clear_preview()
            self.preview_canvas.create_text(190, 110, text=f"無法預覽圖片: {str(e)}", fill="red", font=("Segoe UI", 10))

    def clear_preview(self):
        self.preview_canvas.delete("all")
        self.image_preview_ref = None

    def import_custom_image(self):
        """Allows user to browse and import their own image."""
        import shutil
        filename = filedialog.askopenfilename(
            title="選擇表格圖片",
            filetypes=[("Image Files", "*.png;*.jpg;*.jpeg"), ("All Files", "*.*")]
        )
        if filename:
            basename = os.path.basename(filename)
            dest_path = os.path.join(self.images_dir, basename)
            try:
                shutil.copy2(filename, dest_path)
                self.refresh_images_list()
                self.img_combobox.set(basename)
                self.on_image_selected(None)
                self.update_status(f"成功匯入自訂圖片: {basename}")
            except Exception as e:
                messagebox.showerror("匯入失敗", f"無法複製圖片: {str(e)}")

    def generate_test_images(self):
        """Calls the helper to dynamically generate mock clean and noisy images."""
        try:
            utils.setup_test_images(self.images_dir)
            self.refresh_images_list()
            messagebox.showinfo("成功", "已成功在 ./images 資料夾中產生測試圖片：\n1. happy_path.png (標準無雜訊)\n2. noisy_path.png (浮水印與雜訊干擾)")
        except Exception as e:
            messagebox.showerror("錯誤", f"產生測試範例圖片失敗: {str(e)}")

    def scan_image(self):
        """Performs image processing and OCR scans on selected file (Mod B)."""
        selected_file = self.img_combobox.get()
        
        # Poka-Yoke: Check if folder is empty (Mod A)
        if not selected_file:
            messagebox.showwarning("警告 (Warning)", "目前沒有可用的圖片！請放置 .png, .jpg 或 .jpeg 表格圖片於 ./images 資料夾。")
            return
            
        full_path = os.path.join(self.images_dir, selected_file)
        self.save_config() # Save any changes in Tesseract path field
        
        # Poka-Yoke: Check if Tesseract path is blank
        if not self.tesseract_cmd:
            # Try to auto-detect one more time
            self.load_config()
            if not self.tesseract_cmd:
                messagebox.showerror("OCR 錯誤", "未設定 Tesseract-OCR 執行檔路徑！\n請使用左側面板的『瀏覽』按鈕設定 tesseract.exe 的安裝位置。")
                return
                
        # Perform Scan
        self.update_status(f"正在執行影像前處理與 OCR 掃描: {selected_file}...")
        self.root.config(cursor="watch")
        self.root.update()
        
        try:
            # Execute scan
            tasks, raw_text = ocr_processor.scan_image_for_tasks(full_path, self.tesseract_cmd)
            self.scanned_tasks = tasks
            
            # Log raw text to stdout for developer inspect
            print("=== RAW OCR TEXT ===")
            print(raw_text)
            print("====================")
            
            # Clear previous table results
            for row in self.tree.get_children():
                self.tree.delete(row)
            self.tardiness_val_lbl.config(text="--", fg=self.fg_light)
            
            # Update Status Bar (Exception Path 1 & Happy Path)
            total_read = len(tasks)
            self.update_status(f"掃描完畢！僅成功讀取 {total_read} 筆完整對應的資料列。")
            
            if total_read > 0:
                # Prompt user to click Calculate
                messagebox.showinfo("掃描完成", f"影像掃描成功！\n共擷取到 {total_read} 筆完整任務資料。\n請點擊右下方『執行 EDD 運算』或『執行 SPT 運算』按鈕以開始排程分配。")
            else:
                messagebox.showwarning("掃描完成", "掃描完畢，但未能擷取到任何完整的任務資料列！\n請確認圖片的表格格式是否包含 T(數字)、L(數字) 且後面緊接三個數字。")
                
        except Exception as e:
            self.scanned_tasks = []
            messagebox.showerror("OCR 執行失敗", f"調用 Tesseract OCR 引擎失敗：\n{str(e)}\n\n請確認：\n1. 左上角 Tesseract 執行檔路徑是否正確。\n2. 電腦是否安裝了 Tesseract 繁體中文/英文包 (eng+chi_tra)。")
            self.update_status("掃描失敗。請確認路徑並重試。")
        finally:
            self.root.config(cursor="")

    def import_document(self):
        """Imports tasks from Excel or Text files by reusing the regex parser."""
        filename = filedialog.askopenfilename(
            title="選擇 Excel 或文字檔",
            filetypes=[("Excel Files", "*.xlsx;*.xls"), ("Text/CSV Files", "*.txt;*.csv"), ("All Files", "*.*")]
        )
        if not filename:
            return
            
        try:
            self.update_status(f"正在讀取檔案: {os.path.basename(filename)}...")
            self.root.config(cursor="watch")
            self.root.update()
            
            raw_text = ""
            if filename.lower().endswith('.txt'):
                with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
                    raw_text = f.read()
            elif filename.lower().endswith(('.csv', '.xlsx', '.xls')):
                import pandas as pd
                if filename.lower().endswith('.csv'):
                    df = pd.read_csv(filename)
                else:
                    df = pd.read_excel(filename)
                
                # Convert each row to a string
                for index, row in df.iterrows():
                    row_str = " ".join(str(val) for val in row.values if pd.notna(val))
                    raw_text += row_str + "\n"
            
            # Pass the aggregated string into the same robust Regex parser
            tasks = ocr_processor.parse_ocr_text(raw_text)
            self.scanned_tasks = tasks
            
            # Clear UI table
            for row in self.tree.get_children():
                self.tree.delete(row)
            self.tardiness_val_lbl.config(text="--", fg=self.fg_light)
            
            total_read = len(tasks)
            if total_read > 0:
                self.update_status(f"讀取完畢！從檔案成功擷取 {total_read} 筆任務資料。")
                messagebox.showinfo("讀取成功", f"檔案讀取成功！\n共擷取到 {total_read} 筆任務資料。\n您可以直接點擊右下方按鈕開始排程分配。")
            else:
                self.update_status("讀取完畢，但未找到有效資料。")
                messagebox.showwarning("讀取失敗", "檔案內未能擷取到任何符合格式的資料列！\n(請確保資料包含 T任務編號、L批號，以及三個數字)")
                
        except Exception as e:
            self.scanned_tasks = []
            messagebox.showerror("檔案讀取失敗", f"無法讀取檔案: {str(e)}")
            self.update_status("讀取失敗。")
        finally:
            self.root.config(cursor="")

    def _insert_schedule_to_tree(self, schedule, prefix_tag=""):
        """Helper method to insert rows into Treeview."""
        for idx, row_data in enumerate(schedule):
            tardiness = row_data["tardiness"]
            row_tag = "late" if tardiness > 0 else "normal"
            stripe_tag = "even" if idx % 2 == 0 else "odd"
            
            task_name = f"{prefix_tag} {row_data['task_id']}".strip()
            
            self.tree.insert("", "end", values=(
                task_name,
                row_data["lot_id"],
                row_data["oht_id"],
                row_data["actual_start"],
                row_data["process_time"],
                row_data["actual_end"],
                row_data["due_date"],
                f"{tardiness} ❌" if tardiness > 0 else "0 ✓"
            ), tags=(row_tag, stripe_tag))

    def calculate_scheduling(self, rule="EDD"):
        """Triggers the scheduling calculation (Mod C) and updates UI results (Mod D)."""
        # Poka-Yoke: Check if scanned data is empty (Exception Path 2)
        if not self.scanned_tasks:
            messagebox.showerror("無效操作 (Blocked)", "請先載入並完成影像掃描，再進行運算派工！")
            return
            
        self.update_status(f"正在執行 {rule} 智慧指派與 OHT 派車運算...")
        
        # Clear previous rows
        for row in self.tree.get_children():
            self.tree.delete(row)
            
        try:
            # Get OHT count from UI
            num_ohts = self.oht_count_var.get()
            if num_ohts <= 0:
                num_ohts = 3 # fallback safety
                
            # 1. Run engine
            if rule == "BOTH":
                res_edd = scheduler.schedule_edd(self.scanned_tasks, num_ohts)
                res_spt = scheduler.schedule_spt(self.scanned_tasks, num_ohts)
                
                self._insert_schedule_to_tree(res_edd["schedule"], "[EDD]")
                self.tree.insert("", "end", values=("---", "---", "===== SPT 結果 =====", "---", "---", "---", "---", "---"), tags=("separator",))
                self._insert_schedule_to_tree(res_spt["schedule"], "[SPT]")
                
                t_edd = res_edd["total_tardiness"]
                t_spt = res_spt["total_tardiness"]
                winner = "EDD" if t_edd <= t_spt else "SPT"
                
                self.tardiness_val_lbl.config(text=f"EDD: {t_edd} | SPT: {t_spt}", fg=self.color_accent)
                self.update_status(f"雙法則比較完成 (OHT數: {num_ohts})！EDD 延遲: {t_edd}, SPT 延遲: {t_spt}。 建議採用 {winner} 法則！")
                
            else:
                if rule == "SPT":
                    res = scheduler.schedule_spt(self.scanned_tasks, num_ohts)
                else:
                    res = scheduler.schedule_edd(self.scanned_tasks, num_ohts)
                
                self._insert_schedule_to_tree(res["schedule"])
                
                total_tardiness = res["total_tardiness"]
                self.tardiness_val_lbl.config(text=str(total_tardiness))
                if total_tardiness > 0:
                    self.tardiness_val_lbl.config(fg=self.color_tardy)
                    self.update_status(f"運算完成 (OHT數: {num_ohts})！總計有延遲指標：總延遲時間 = {total_tardiness}。部分任務有紅色標示警示。")
                else:
                    self.tardiness_val_lbl.config(fg=self.color_ok)
                    self.update_status(f"運算完成 (OHT數: {num_ohts})！所有任務皆順利完成，總延遲時間 = 0！")
                
        except Exception as e:
            messagebox.showerror("計算失敗", f"派車邏輯計算中斷: {str(e)}")

    def export_to_excel(self):
        """Exports the current treeview contents to an Excel file."""
        if not self.tree.get_children():
            messagebox.showwarning("警告", "目前沒有排程資料可以匯出！")
            return
            
        import pandas as pd
        from tkinter import filedialog
        
        filename = filedialog.asksaveasfilename(
            title="匯出 Excel",
            defaultextension=".xlsx",
            filetypes=[("Excel Files", "*.xlsx"), ("All Files", "*.*")],
            initialfile="OHT_Schedule_Results.xlsx"
        )
        
        if not filename:
            return
            
        try:
            # Extract data from treeview
            columns = [self.tree.heading(c)["text"] for c in self.tree["columns"]]
            data = []
            for item in self.tree.get_children():
                tags = self.tree.item(item, "tags")
                values = self.tree.item(item, "values")
                if tags and "separator" in tags:
                    data.append([v if v else "---" for v in values])
                else:
                    data.append(values)
                
            df = pd.DataFrame(data, columns=columns)
            df.to_excel(filename, index=False)
            messagebox.showinfo("成功", f"資料已成功匯出至：\n{filename}")
            self.update_status("已成功匯出 Excel 報表！")
        except Exception as e:
            messagebox.showerror("匯出失敗", f"匯出 Excel 時發生錯誤：\n{str(e)}")
            self.update_status("讀取文件失敗。")

    def open_manual_input(self):
        """Opens a popup window for the user to manually paste raw text."""
        popup = tk.Toplevel(self.root)
        popup.title("📝 手動輸入排程資料")
        popup.geometry("550x450")
        popup.configure(bg=self.bg_color)
        popup.transient(self.root)
        popup.grab_set()
        
        # Center the popup
        popup.geometry("+%d+%d" % (self.root.winfo_rootx() + 50, self.root.winfo_rooty() + 50))
        
        lbl = ttk.Label(popup, text="請直接貼上或輸入資料 (每行包含: 任務名稱, 批號, 可開始時間, 搬運時間, 需求到達時間)\n系統將自動忽略中文與雜訊！", style="Card.TLabel", wraplength=500)
        lbl.pack(pady=10, padx=10, fill="x")
        
        text_area = tk.Text(popup, height=15, font=("Consolas", 11), bg="#1e293b", fg="#ffffff", insertbackground="white")
        text_area.pack(pady=5, padx=10, fill="both", expand=True)
        
        # Pre-fill with example or current scanned text if empty? Let's just leave it empty.
        text_area.insert("1.0", "T1 L1 0 8 14\nT2 L2 0 6 12\n")
        
        def apply_input():
            raw_text = text_area.get("1.0", tk.END)
            try:
                tasks = ocr_processor.parse_ocr_text(raw_text)
                if not tasks:
                    messagebox.showwarning("警告", "無法從輸入的內容解析出任何任務資料！", parent=popup)
                    return
                self.scanned_tasks = tasks
                self.update_status(f"成功手動匯入 {len(tasks)} 筆任務。")
                self.tardiness_val_lbl.config(text="0", fg=self.color_ok)
                self.tree.delete(*self.tree.get_children())
                messagebox.showinfo("成功", f"成功解析 {len(tasks)} 筆任務資料！", parent=popup)
                popup.destroy()
            except Exception as e:
                messagebox.showerror("錯誤", f"解析失敗: {str(e)}", parent=popup)
                
        btn_frame = ttk.Frame(popup, style="Card.TFrame")
        btn_frame.pack(fill="x", pady=10, padx=10)
        
        apply_btn = ttk.Button(btn_frame, text="✅ 確認套用", style="Action.TButton", command=apply_input)
        apply_btn.pack(side="right", ipady=5, ipadx=10)
        
        cancel_btn = ttk.Button(btn_frame, text="取消", style="Accent.TButton", command=popup.destroy)
        cancel_btn.pack(side="right", ipady=5, ipadx=10, padx=(0, 10))

    def update_status(self, msg):
        """Updates the status bar text."""
        self.status_bar.config(text=f" 狀態列: {msg}")

if __name__ == "__main__":
    root = tk.Tk()
    app = OHTSchedulerApp(root)
    root.mainloop()
