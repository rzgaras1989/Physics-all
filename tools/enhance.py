"""Raises the quality of the photographs of the booklet: 3x Lanczos, light denoise, gentle sharpening.
usage: python3 enhance.py build/out/media s1-01 s3-01 ...   ->  writes <name>u.webp next to the originals"""
import sys, cv2, numpy as np
d = sys.argv[1]
for n in sys.argv[2:]:
    im = cv2.imread(f'{d}/{n}.webp', cv2.IMREAD_COLOR)
    if im is None:
        from PIL import Image
        im = cv2.cvtColor(np.array(Image.open(f'{d}/{n}.webp').convert('RGB')), cv2.COLOR_RGB2BGR)
    h, w = im.shape[:2]
    big = cv2.resize(im, (w * 3, h * 3), interpolation=cv2.INTER_LANCZOS4)
    big = cv2.fastNlMeansDenoisingColored(big, None, 2.5, 2.5, 5, 15)
    blur = cv2.GaussianBlur(big, (0, 0), 1.6)
    big = cv2.addWeighted(big, 1.55, blur, -0.55, 0)
    cv2.imwrite(f'{d}/{n}u.webp', big, [cv2.IMWRITE_WEBP_QUALITY, 90])
    print(n, (w, h), '->', big.shape[1::-1])
