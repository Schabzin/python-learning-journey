from PIL import Image, ImageDraw, ImageFont
from qr_make import make_qr

W, H = 1200, 1600
CREAM, NAVY, ORANGE = "#FBF6EE", "#1B3A5C", "#E8742A"

def font(size, bold=False):
    """Arial on Windows; Pillow's own font if Arial isn't there."""
    try:
        return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)
    except OSError:
        return ImageFont.load_default(size)

def centre(draw, y, text, f, colour):
    """Write text in the middle of the card at height y."""
    left, top, right, bottom = draw.textbbox((0, 0), text, font=f)
    x = (W - (right - left)) // 2
    draw.text((x, y), text, font=f, fill=colour)

def make_card(code, headline, filename):
    qr_file = f"qr_{code}.png"
    link = make_qr(code, qr_file)
    card = Image.new("RGB", (W, H), CREAM)
    draw = ImageDraw.Draw(card)
    centre(draw, 110, headline, font(80, bold=True), NAVY)
    qr = Image.open(qr_file).convert("RGB").resize((700, 700), Image.NEAREST)
    card.paste(qr, ((W - 700) // 2, 300))
    centre(draw, 1060, "Scan with your phone camera", font(48), NAVY)
    centre(draw, 1180, f"or say {code} at the till", font(64, bold=True), ORANGE)
    card.save(filename)
    return link


if __name__ == "__main__":
    make_card("P5", "Specials on WhatsApp", "card_P5.png")
    print("save card_P5.png")