
from PIL import Image
from PIL.ExifTags import IFD
from pathlib import Path

INPUT_DIR = Path("input")
OUTPUT_DIR = Path("output")


def convert_to_decimal(dms, ref):
    """
    將度分秒 DMS 轉換成十進位 DD
    """

    degrees = float(dms[0])
    minutes = float(dms[1])
    seconds = float(dms[2])

    decimal = degrees + minutes / 60 + seconds / 3600

    # 南緯、西經為負數
    if ref in ("S", "W"):
        decimal = -decimal

    return decimal


def get_gps(image_path):

    image = Image.open(image_path)
    exif = image.getexif()

    # 取得 GPS EXIF 資訊
    gps_info = exif.get_ifd(IFD.GPSInfo)

    if not gps_info:
        return None

    latitude = gps_info.get(2)
    latitude_ref = gps_info.get(1)

    longitude = gps_info.get(4)
    longitude_ref = gps_info.get(3)

    if not all([
        latitude,
        latitude_ref,
        longitude,
        longitude_ref
    ]):
        return None

    lat = convert_to_decimal(latitude, latitude_ref)
    lon = convert_to_decimal(longitude, longitude_ref)

    return lat, lon
    
    
def clear_folder(folder_path):

    for item in folder_path.iterdir():

        if item.is_file():
            item.unlink()

        elif item.is_dir():
            import shutil
            shutil.rmtree(item)


def main():

    OUTPUT_DIR.mkdir(exist_ok=True)

    # 找出 input 裡面的圖片
    image_files = []

    for file in INPUT_DIR.iterdir():
        if file.suffix.lower() in [".jpg", ".jpeg", ".tif", ".tiff"]:
            image_files.append(file)

    if not image_files:
        print("找不到圖片！")
        return

    for image_path in image_files:

        gps = get_gps(image_path)

        if gps is None:
            print(f"{image_path.name}：沒有 GPS 資訊")
            continue

        lat, lon = gps

        print(f"File: {image_path.name}")
        print(f"Latitude : {lat:.6f}")
        print(f"Longitude: {lon:.6f}")

        # Google Maps URL
        map_url = f"https://www.google.com/maps?q={lat},{lon}"

        print(f"Google Maps: {map_url}")

        # 輸出 TXT
        output_file = OUTPUT_DIR / "gps.txt"

        with output_file.open("a", encoding="utf-8") as f:
            f.write(f"{image_path.name}\n")
            f.write(f"{lat:.6f}, {lon:.6f}\n")
            f.write(f"{map_url}\n\n")
            
            
    # 4. 清空資料夾
    clear_folder(INPUT_DIR)
    clear_folder(OUTPUT_DIR)


if __name__ == "__main__":
    main()
