"""LSB steganography for PNG and BMP images."""

from PIL import Image

TERMINATOR_BITS = "0" * 16  # two zero bytes mark the end of the message


def _bits_from_text(text):
    return "".join(f"{byte:08b}" for byte in text.encode("utf-8")) + TERMINATOR_BITS


def capacity_bits(image_path):
    try:
        img = Image.open(image_path).convert("RGB")
        width, height = img.size
        return width * height * 3
    except Exception:
        return 0


def max_message_length(image_path):
    return max(0, capacity_bits(image_path) // 8 - 2)


def hide_text(image_path, text, output_path):
    try:
        img = Image.open(image_path).convert("RGB")
    except Exception as exc:
        return f"Error: cannot open image ({exc})"

    if not text:
        return "Error: the message is empty."

    bits = _bits_from_text(text)
    width, height = img.size
    capacity = width * height * 3
    if len(bits) > capacity:
        spare = max_message_length(image_path)
        return f"Error: message too large. This image holds {spare} characters."

    index = 0
    pixels = []
    for pixel in img.getdata():
        channels = list(pixel[:3])
        for pos in range(3):
            if index < len(bits):
                channels[pos] = (channels[pos] & ~1) | int(bits[index])
                index += 1
        pixels.append(tuple(channels))

    out = Image.new("RGB", (width, height))
    out.putdata(pixels)
    try:
        if output_path.lower().endswith((".jpg", ".jpeg")):
            return "Error: JPEG compression destroys LSB data. Save as PNG or BMP."
        out.save(output_path)
    except Exception as exc:
        return f"Error: cannot save ({exc})"
    return f"Saved {output_path} ({width}x{height}, {len(text)} characters hidden)."


def extract_text(image_path):
    try:
        img = Image.open(image_path).convert("RGB")
    except Exception as exc:
        return f"Error: cannot open image ({exc})"

    bits = "".join(str(channel & 1) for pixel in img.getdata() for channel in pixel[:3])
    data = bytearray()
    for start in range(0, len(bits) - 7, 8):
        data.append(int(bits[start:start + 8], 2))
        if len(data) >= 2 and data[-1] == 0 and data[-2] == 0:
            data = data[:-2]
            break
    if not data:
        return "No hidden message found (or the image was re-saved as JPEG)."
    return data.decode("utf-8", "replace")
