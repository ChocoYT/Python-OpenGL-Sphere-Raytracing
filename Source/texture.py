import imageio.v2 as iio
import numpy      as np
from PIL       import Image
from OpenGL.GL import *

def loadTexture(path: str, flip: bool | None = True):
    # Load Image
    image = Image.open(path).convert("RGB")
    if flip:  image = image.transpose(Image.FLIP_TOP_BOTTOM).tobytes()
    width, height = image.size

    # Generate Texture
    textureID = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, textureID)

    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB8, width, height, 0, GL_RGB, GL_UNSIGNED_BYTE, image)

    # Set Sampler Parameters
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)

    glBindTexture(GL_TEXTURE_2D, 0)
    
    return textureID

def loadHDRTexture(path: str, flip: bool | None = True):
    # Load HDR Image (float32)
    image = iio.imread(path)
    if image.dtype != np.float32:
        image = image.astype(np.float32)
    
    height, width, channels = image.shape
    if channels == 3:
        format = GL_RGB
    elif channels == 4:
        format = GL_RGBA
    else:
        raise ValueError("Unsupported number of channels in HDR image")

    if flip:  image = np.flipud(image)

    # Upload to OpenGL
    textureID = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, textureID)
    
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB32F, width, height, 0, format, GL_FLOAT, image)

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)

    glBindTexture(GL_TEXTURE_2D, 0)
    
    return textureID
