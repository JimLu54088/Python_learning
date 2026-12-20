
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
GRID_SIZE = 2
IMAGES_PER_COLLAGE = 2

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
    canvas = Image.new(
        "RGB",
        (OUTPUT_SIZE, OUTPUT_SIZE),
        (255, 255, 255)
    )

    # 每一列要放幾張照片
    row_layouts = {
        1: [1],
        2: [2]
    }

    row_counts = row_layouts[len(images)]
    row_height = OUTPUT_SIZE / len(row_counts)

    PADDING = 10
    image_index = 0

    for row, col_count in enumerate(row_counts):

        cell_width = OUTPUT_SIZE / col_count

        for col in range(col_count):

            if image_index >= len(images):
                break

            image_path = images[image_index]
            image_index += 1

            # 讀取圖片並修正 EXIF 方向
            with Image.open(image_path) as source:
                img = ImageOps.exif_transpose(source).convert("RGBA")

            # 計算目前圖片的格子範圍
            x1 = round(col * cell_width) + PADDING
            y1 = round(row * row_height) + PADDING
            x2 = round((col + 1) * cell_width) - PADDING
            y2 = round((row + 1) * row_height) - PADDING

            # 保持比例縮放，不裁切
            target_width = x2 - x1
            target_height = y2 - y1

            scale = min(
                target_width / img.width,
                target_height / img.height
            )

            new_width = round(img.width * scale)
            new_height = round(img.height * scale)

            img = img.resize(
                (new_width, new_height),
                Image.Resampling.LANCZOS
            )
            
            # 在格子中央置中
            paste_x = x1 + (x2 - x1 - img.width) // 2
            paste_y = y1 + (y2 - y1 - img.height) // 2

            canvas.paste(img, (paste_x, paste_y), img)

    canvas.save(output_path, "JPEG", quality=95)



# ======================================
# 開始批次處理
# ======================================

for i in range(total_output):

    start = i * IMAGES_PER_COLLAGE
    end = start + IMAGES_PER_COLLAGE

    # 取得目前這一組的圖片
    current_images = image_files[start:end]

    output_filename = f"collage2X1_{i + 1:03d}.jpg"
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
