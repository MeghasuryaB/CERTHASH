import qrcode
import os
from PIL import Image

QR_CODE_DIR = os.path.join(os.path.dirname(__file__), '..', 'certificates', 'qrcodes')

def generate_qr_code(folio_no, certificate_hash, base_url="http://127.0.0.1:5000"):
    """
    Generate a QR code for a certificate
    QR code contains the verification URL with hash
    """

    # Create verification URL
    verification_url = f"{base_url}/verify/{folio_no}/{certificate_hash}"

    # Create QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=4,
    )

    qr.add_data(verification_url)
    qr.make(fit=True)

    # Style the QR code
    qr_image = qr.make_image(
        fill_color="black",
        back_color="white"
    ).convert('RGB')

    # Save the QR code
    os.makedirs(QR_CODE_DIR, exist_ok=True)
    qr_filename = f"qr_{folio_no}.png"
    qr_path = os.path.join(QR_CODE_DIR, qr_filename)
    qr_image.save(qr_path)

    print(f"✅ QR Code generated: {qr_path}")
    return qr_path, verification_url


def get_qr_path(folio_no):
    """
    Get the QR code path for a given folio number
    """
    qr_filename = f"qr_{folio_no}.png"
    qr_path = os.path.join(QR_CODE_DIR, qr_filename)

    if os.path.exists(qr_path):
        return qr_path
    return None


# Test the QR code generation
if __name__ == '__main__':
    test_path, test_url = generate_qr_code(
        folio_no="PEC25E14236",
        certificate_hash="abc123testhash456"
    )
    print(f"✅ QR Code saved at: {test_path}")
    print(f"✅ Verification URL: {test_url}")