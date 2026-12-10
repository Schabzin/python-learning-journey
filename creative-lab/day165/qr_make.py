import qrcode
import cv2

BASE = "http://127.0.0.1:5000/go/"

def make_qr(code, filename):
    """Draw the QR for one code and save it as a PNG."""
    link = BASE + code
    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(link)
    qr.make(fit=True)
    qr.make_image(fill_color="black", back_color="white").save(filename)
    return link

def read_qr(filename):
    """Ask OpenCV what the picture says. '' if it can't read it."""
    image = cv2.imread(filename)
    text, points, _ = cv2.QRCodeDetector().detectAndDecode(image)
    return text

if __name__ == "__main__":
    link = make_qr("P5", "qr_P5.png")
    back = read_qr("qr_P5.png")
    print("wrote:", link)
    print("read: ", back)
    print("MATCH" if back == link else "DOES NOT MATCH - don't print this")