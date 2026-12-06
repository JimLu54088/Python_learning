
import math
from pathlib import Path
from PIL import Image, ImageOps

# ======================================
# 基本設定
# ======================================

BASE_DIR = Path(__file__).parent

INPUT_DIR = BASE_DIR / "input"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_SIZE = 2048
GRID_SIZE = 3
IMAGES_PER_COLLAGE = 9

# 支援的圖片格式
SUPPORTED_FORMATS = {
    ".jpg", ".jpeg", ".png", ".bmp",
    ".webp", ".tif", ".tiff"
}


# ======================================
# 建立資料夾
# ======================================

INPUT_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


# ======================================
# 取得圖片並按照修改日期排序
# ======================================

image_files = [
    f for f in INPUT_DIR.iterdir()
    if f.is_file() and f.suffix.lower() in SUPPORTED_FORMATS
]

# 修改日期：由舊到新
image_files.sort(key=lambda f: f.name.lower())

total_images = len(image_files)

# 計算預計產出幾張
total_output = math.ceil(total_images / IMAGES_PER_COLLAGE)

print("================================")
print("       Photo Collage Tool")
print("================================")
print(f"Input 圖片數量 : {total_images}")
print(f"預計輸出數量   : {total_output}")
print("================================")


# ======================================
# 合成單張九宮格
# ======================================

def create_collage(images, output_path):

    # 建立 2048 x 2048 白色畫布
    canvas = Image.new(
        "RGB",
        (OUTPUT_SIZE, OUTPUT_SIZE),
        (255, 255, 255)
    )

    cell_size = OUTPUT_SIZE / GRID_SIZE

    for index, image_path in enumerate(images):

        # 讀取圖片並修正 iPhone EXIF 方向
        with Image.open(image_path) as source:
            img = ImageOps.exif_transpose(source).convert("RGBA")

        # 計算九宮格位置
        row = index // GRID_SIZE
        col = index % GRID_SIZE

        # 每格的實際邊界
        x1 = round(col * cell_size)
        y1 = round(row * cell_size)
        x2 = round((col + 1) * cell_size)
        y2 = round((row + 1) * cell_size)

        # 每張照片之間，以及照片與格子邊界的留白
        PADDING = 10
        
        cell_width = x2 - x1 - PADDING * 2
        cell_height = y2 - y1 - PADDING * 2
        
        x1 += PADDING
        y1 += PADDING

        # 保持原始比例，縮小至格子範圍內
        img.thumbnail(
            (cell_width, cell_height),
            Image.Resampling.LANCZOS
        )

        # 置中
        paste_x = x1 + (cell_width - img.width) // 2
        paste_y = y1 + (cell_height - img.height) // 2

        # 貼到畫布上，透明部分以白色呈現
        canvas.paste(img, (paste_x, paste_y), img)

    # 儲存 JPEG
    canvas.save(
        output_path,
        "JPEG",
        quality=95
    )


# ======================================
# 開始批次處理
# ======================================

for i in range(total_output):

    start = i * IMAGES_PER_COLLAGE
    end = start + IMAGES_PER_COLLAGE

    # 取得目前這一組的圖片
    current_images = image_files[start:end]

    output_filename = f"collage_{i + 1:03d}.jpg"
    output_path = OUTPUT_DIR / output_filename

    print(
        f"Processing {i + 1}/{total_output} : "
        f"{len(current_images)} images"
    )

    create_collage(current_images, output_path)


# ======================================
# 完成
# ======================================

print("================================")
print("所有圖片處理完成！")
print(f"Input  : {total_images}")
print(f"Output : {total_output}")
print(f"位置   : {OUTPUT_DIR}")
print("================================")
