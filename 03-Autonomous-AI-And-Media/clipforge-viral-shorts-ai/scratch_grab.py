from PIL import ImageGrab

img = ImageGrab.grab()
img.save("data/outputs/desktop_screenshot.png")
print("Saved desktop screenshot to data/outputs/desktop_screenshot.png")
