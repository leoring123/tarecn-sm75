"""H3 canvas and frame-grid helpers.

H3 requires a canvas aligned to 32 pixels and a frame count ``n`` with
``n % 17 == 5`` at 24 fps.
"""


def snap_size(width, height, minimum=160, align=32):
    """Round width/height down to the H3 32-pixel grid."""
    return (max(minimum, (width // align) * align),
            max(minimum, (height // align) * align))


def snap_frames(frames, modulus=17, remainder=5):
    """Round a frame count up to the nearest valid H3 grid value."""
    if frames % modulus == remainder:
        return frames
    return ((frames - remainder) // modulus + 1) * modulus + remainder
