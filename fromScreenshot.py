import sys
import cv2
import numpy as np
import pytesseract
from PIL import Image
pytesseract.pytesseract.tesseract_cmd = 'C:/Program Files/Tesseract-OCR/tesseract.exe'

if len(sys.argv) < 2:
    sys.exit("Usage: python fromScreenshot.py <image>")
image = cv2.imread(sys.argv[1])

gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
blur = cv2.GaussianBlur(gray, (11,11), 0)
blur = cv2.Laplacian(blur,cv2.CV_16S)
blur = cv2.convertScaleAbs(blur)

bright = cv2.addWeighted(blur, 4, np.zeros(blur.shape, blur.dtype), 0, 0)

thresh = cv2.threshold(blur, 5, 255, cv2.THRESH_BINARY_INV)[1] # Use this to get a mask of ROI's for detecting text??




# thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
# thresh = cv2.adaptiveThreshold(blur,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY,11,2)
# thresh = cv2.threshold(thresh, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
# Morph open to remove noise and invert image
# kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3,3))
# opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=1)
# invert = 255 - opening

# # Perform text extraction
# data = pytesseract.image_to_string(thresh, lang='eng', config='--psm 6')
# print(data)




# cv2.imshow('thresh', thresh)
# cv2.imshow('opening', opening)
# cv2.imshow('invert', invert)
# cv2.waitKey()
txt = pytesseract.image_to_string(thresh, config="--oem 3 --psm 4")
print(txt)


# img = cv2.bitwise_not(thresh)
# _, binary = cv2.threshold(img, 150, 255, cv2.THRESH_BINARY)
# txt = pytesseract.image_to_string(binary, config="--oem 3 --psm 4")
cv2.imshow('thresh', thresh)

cv2.waitKey()