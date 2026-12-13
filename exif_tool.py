"""Read and remove EXIF metadata from images."""

from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS

KEEPABLE = {"Make", "Model", "DateTime", "Software", "LensModel"}


def get_exif_data(image_path):
    try:
        img = Image.open(image_path)
        exif = img.getexif()
        if not exif:
            return {"Status": "No EXIF data found."}

        data = {}
        for tag_id, value in exif.items():
            name = TAGS.get(tag_id, tag_id)
            if name == "GPSInfo":
                gps = {}
                for key, val in value.items():
                    gps[GPSTAGS.get(key, key)] = val
                data["GPSInfo"] = gps
            elif name == "ExifOffset":
                continue
            else:
                data[name] = str(value)

        try:
            for tag_id, value in exif.get_ifd(0x8769).items():
                name = TAGS.get(tag_id, tag_id)
                if name not in data:
                    data[name] = str(value)
        except Exception:
            pass

        if "GPSInfo" not in data:
            data["GPS"] = "Not present"
        return data
    except Exception as exc:
        return {"Error": str(exc)}


def strip_exif(source, destination):
    try:
        img = Image.open(source)
        clean = Image.new(img.mode, img.size)
        clean.putdata(list(img.getdata()))
        clean.save(destination)
        return f"Clean copy saved to {destination}. EXIF data removed."
    except Exception as exc:
        return f"Error: {exc}"


def has_gps(image_path):
    data = get_exif_data(image_path)
    return "GPSInfo" in data
