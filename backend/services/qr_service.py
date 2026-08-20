from io import BytesIO

import qrcode
import qrcode.image.svg


def png_qr(data):
    image = qrcode.make(data)
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    buffer.seek(0)
    return buffer


def svg_qr(data):
    factory = qrcode.image.svg.SvgPathImage
    image = qrcode.make(data, image_factory=factory)
    buffer = BytesIO()
    image.save(buffer)
    buffer.seek(0)
    return buffer
