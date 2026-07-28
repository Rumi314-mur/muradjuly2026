import numpy as np

def mandelbrot(width=80, height=40, max_iter=100):
    chars = " .:-=+*#%@"
    real = np.linspace(-2.2, 1.0, width)
    imag = np.linspace(-1.2, 1.2, height)
    
    for y in imag:
        row = ""
        for x in real:
            c = complex(x, y)
            z = 0
            n = 0
            while abs(z) <= 2 and n < max_iter:
                z = z*z + c
                n += 1
            # map escape speed to a character
            row += chars[int(n / max_iter * (len(chars) - 1))]
        print(row)

mandelbrot()