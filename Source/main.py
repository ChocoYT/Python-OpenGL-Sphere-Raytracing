import glfw
import numpy     as np
import OpenGL.GL as gl

from camera   import Camera
from settings import SCREEN_WIDTH, SCREEN_HEIGHT
from shader   import createProgram, createComputeProgram
from texture  import loadTexture, loadHDRTexture
from uniform  import createUniform

def main() -> None:
    glfw.init()
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 4)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
    
    window = glfw.create_window(SCREEN_WIDTH, SCREEN_HEIGHT, "Sphere Raytracing", None, None)
    if window is None:
        print("Failed to create glfw window")
        return
    
    glfw.make_context_current(window)
    gl.glViewport(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
    
    ## Buffers
    
    # VAO and VBO
    quadVertices = np.array([
        -1.0, -1.0,
         1.0, -1.0,
        -1.0,  1.0,
         1.0,  1.0,
    ], dtype=np.float32)

    VAO = gl.glGenVertexArrays(1)
    VBO = gl.glGenBuffers(1)
    
    gl.glBindVertexArray(VAO)
    gl.glBindBuffer(gl.GL_ARRAY_BUFFER, VBO)
    gl.glBufferData(gl.GL_ARRAY_BUFFER, quadVertices.nbytes, quadVertices, gl.GL_STATIC_DRAW)

    gl.glEnableVertexAttribArray(0)
    gl.glVertexAttribPointer(0, 2, gl.GL_FLOAT, gl.GL_FALSE, 0, None)

    gl.glBindBuffer(gl.GL_ARRAY_BUFFER, 0)
    gl.glBindVertexArray(0)
    
    ## Programs
    
    # Vertex and Fragment
    with open("Shaders\\default.vert", "r") as f:
        vertexSource = f.read()
    with open("Shaders\\default.frag", "r") as f:
        fragmentSource = f.read()
    program = createProgram(vertexSource, fragmentSource)
    
    # Compute
    outputTexture = gl.glGenTextures(1)
    gl.glActiveTexture(gl.GL_TEXTURE0)
    gl.glBindTexture(gl.GL_TEXTURE_2D, outputTexture)
    gl.glTexStorage2D(gl.GL_TEXTURE_2D, 1, gl.GL_RGBA32F, SCREEN_WIDTH, SCREEN_HEIGHT)
    
    previousTexture = gl.glGenTextures(1)
    gl.glActiveTexture(gl.GL_TEXTURE1)
    gl.glBindTexture(gl.GL_TEXTURE_2D, previousTexture)
    gl.glTexStorage2D(gl.GL_TEXTURE_2D, 1, gl.GL_RGBA32F, SCREEN_WIDTH, SCREEN_HEIGHT)
    
    with open("Shaders\\default.comp", "r") as f:
        computeSource = f.read()
    computeProgram = createComputeProgram(computeSource)
    
    # Textures
    gl.glUseProgram(computeProgram)
    skymapTexture = loadHDRTexture("Resources/noon_sky.hdr", flip=False)
    
    gl.glActiveTexture(gl.GL_TEXTURE2)
    gl.glBindTexture(gl.GL_TEXTURE_2D, skymapTexture)
    gl.glUniform1i(gl.glGetUniformLocation(computeProgram, "skymap"), 2)
    
    # Initialisation
    camera = Camera(window, (0.0, 0.2, -1.0), (0.0, 90, 0.0))

    while not glfw.window_should_close(window):
        
        # Input
        if (glfw.get_key(window, glfw.KEY_ESCAPE) == glfw.PRESS):
            glfw.set_window_should_close(window, True)
            
        camera.update()
            
        ## Rendering
        
        # Clear Screen
        gl.glClearColor(0, 0, 0, 1)
        gl.glClear(gl.GL_COLOR_BUFFER_BIT)
        
        # Compute
        gl.glUseProgram(computeProgram)
        gl.glBindImageTexture(0, outputTexture,   0, gl.GL_FALSE, 0, gl.GL_WRITE_ONLY, gl.GL_RGBA32F)
        gl.glBindImageTexture(1, previousTexture, 0, gl.GL_FALSE, 0, gl.GL_READ_WRITE, gl.GL_RGBA32F)
        
        createUniform(computeProgram, "cameraPosition", camera.position)
        createUniform(computeProgram, "cameraFront",    camera.front)
        createUniform(computeProgram, "cameraRight",    camera.right)
        createUniform(computeProgram, "cameraUp",       camera.up)
        createUniform(computeProgram, "FOV",            float(camera.FOV))
        createUniform(computeProgram, "NEAR",           float(camera.NEAR))
        createUniform(computeProgram, "FAR",            float(camera.FAR))
        createUniform(computeProgram, "resolution",     (SCREEN_WIDTH, SCREEN_HEIGHT))

        gl.glDispatchCompute((SCREEN_WIDTH + 15) // 16, (SCREEN_HEIGHT + 15) // 16, 1)
        gl.glMemoryBarrier(gl.GL_SHADER_IMAGE_ACCESS_BARRIER_BIT)
        
        # Quad
        gl.glUseProgram(program)
        gl.glUniform1i(gl.glGetUniformLocation(program, "outputTexture"), 0)
        gl.glActiveTexture(gl.GL_TEXTURE0)
        gl.glBindTexture(gl.GL_TEXTURE_2D, outputTexture)

        gl.glBindVertexArray(VAO)
        gl.glDrawArrays(gl.GL_TRIANGLE_STRIP, 0, 4)
        gl.glBindVertexArray(0)
        
        ## Event Checking
        glfw.swap_buffers(window)
        glfw.poll_events()


if __name__ == "__main__":
    main()
    
    glfw.terminate()
    exit()
