import cv2
import numpy as np
import pytesseract
from PIL import Image
pytesseract.pytesseract.tesseract_cmd = 'C:/Program Files/Tesseract-OCR/tesseract.exe'


cv2.namedWindow("preview")
vc = cv2.VideoCapture(0)

if vc.isOpened(): # try to get the first frame
    rval, frame = vc.read()
else:
    rval = False



while rval:
    # Stores colors as [B,G,R] ?
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    custom_config = r'--oem 3 --psm 6'

   


    data = pytesseract.image_to_data(Image.fromarray(frame), config=custom_config, output_type='dict')
    

    # frame = cv2.adaptiveThreshold(frame,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY,11,2)

    # blur = cv2.GaussianBlur(frame,(5,5),0)
    # _,frame = cv2.threshold(blur,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)


    blur = cv2.GaussianBlur(frame, (3,3), 0)
    thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]

    # Morph open to remove noise and invert image
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3,3))
    opening = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel, iterations=1)
    frame = 255 - opening

    print(pytesseract.image_to_string(frame, lang='eng', config='--psm 6'))


    for i in range(len(data['text'])):
        (x,y,w,h) = (data['left'][i],data['top'][i],data['width'][i], data['height'][i])
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255,0, 0), 2)
        cv2.putText(frame, data['text'][i], (x, y), cv2.FONT_HERSHEY_COMPLEX, 1, (50, 100, 255), 2)
    
    cv2.imshow("preview", frame)
    cv2.imshow('thresh', thresh)
    rval, frame = vc.read()
    key = cv2.waitKey(20)
    if key == 27: # exit on ESC
        break

vc.release()
cv2.destroyWindow("preview")
