from PIL import Image
import os

d = r"C:\Users\Vinay\Desktop\Huddle-Dev\Project report\extracted_logos"
for f in os.listdir(d):
    p = os.path.join(d, f)
    im = Image.open(p)
    print(f, im.size, im.mode)
