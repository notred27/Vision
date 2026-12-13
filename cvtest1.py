import cv2
import numpy as np
import pytesseract
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = 'C:/Program Files/Tesseract-OCR/tesseract.exe'

input_video_path = 'cv_test1.mp4'  # a test video (not included in the repo)

# Capture when space bar is held down, trace bottom left to right, and then side bottom to top
# Capture when you see a hand with fingers pointing in an L
# USe droid cam (either over wired connection or localhost) to get real time video feed



mask_lower = np.array([110, 100, 120], np.uint8) 
mask_upper = np.array([172, 200, 200], np.uint8) 



# mask_lower = np.array([150, 90, 40], np.uint8) 
# mask_upper = np.array([172, 180, 90], np.uint8) 


cap = cv2.VideoCapture(input_video_path)

path = []
startFrame = []
endFrame = []

while(cap.isOpened()):
    ret, source = cap.read()
    # print(frame[0], ret)
    if ret:
        # source = cv2.resize(source, (540, 960)) 

        frame = cv2.cvtColor(source, cv2.COLOR_BGR2HSV)

        mask = cv2.inRange(frame, mask_lower, mask_upper) 

        contours, hierarchy = cv2.findContours(mask, 
                                           cv2.RETR_TREE, 
                                           cv2.CHAIN_APPROX_SIMPLE) 

        x, y, w, h = None, None, None, None

        mask = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)


        for pic, contour in enumerate(contours): 
            area = cv2.contourArea(contour) 
            if(area > 100): 
                x, y, w, h = cv2.boundingRect(contour) 
                frame = cv2.circle(frame, (x + int(w/2), y + int(h/2)),  
                                        min(w,h),  
                                        (0, 0, 255), 2) 
                
                mask = cv2.circle(mask, (x + int(w/2), y + int(h/2)),  
                                        min(w,h),  
                                        (0, 0, 255), 2) 
                
                # cv2.putText(frame, "Pointer", (x, y), 
                #             cv2.FONT_HERSHEY_SIMPLEX, 1.0, 
                #             (255, 0, 255))     

        for pt in path:
            mask = cv2.circle(mask, (pt[0], pt[1]), 10, (255,0,0), 8)
        
        display1 = cv2.resize(frame, (270, 480)) 
        display2 = cv2.resize(mask, (270, 480)) 


        cv2.imshow("view", display1)
        cv2.imshow("mask", display2)

        key = cv2.waitKey(10)

        if key == 27: # exit on ESC
            break

        if key == 32:
            path.append([x, y])

            if len(startFrame) == len(endFrame):
                startFrame.append(source)
            else:
                endFrame.append(source)



    else:
        break

cap.release()
cv2.destroyAllWindows()


print(path)
# print("Num start frames:", len(startFrame))
print("Num end frames:", len(endFrame))


start = startFrame[0]
end = endFrame[0]


def setTextRect(start, end, frame, padding=50):

    # cv2.rectangle(frame, (min(start[0], end[0]) - padding, min(start[1], end[1])- padding), (max(start[0], end[0])+ padding, max(start[1], end[1]) + padding), (255,0, 0), 2)
    # frame = (255-frame)
    
    # frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    frame = cv2.GaussianBlur(frame,(3,3),0)
    _,frame = cv2.threshold(frame,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)

    return frame[(min(start[1], end[1])- padding):(max(start[1], end[1]) + padding), (min(start[0], end[0]) - padding):(max(start[0], end[0])+ padding)]


white_mask_lower = np.array([0, 0, 220], np.uint8) 
white_mask_upper = np.array([255, 255, 255], np.uint8) 

end_w = cv2.inRange(end, white_mask_lower, white_mask_upper) 
end_w = setTextRect(path[0], path[1], end_w)


black_mask_lower = np.array([0, 0, 0], np.uint8) 
black_mask_upper = np.array([255, 255, 60], np.uint8) 

end_b = cv2.inRange(end, black_mask_lower, black_mask_upper) 
end_b = setTextRect(path[0], path[1], end_b)

# start = setTextRect(path[0], path[1], start)





# txt1 = pytesseract.image_to_string(start, config="-l eng --oem 3 --psm 11")
txt2 = pytesseract.image_to_string(end_w, config="-l eng --oem 3 --psm 11")
txt2 = pytesseract.image_to_string(end_b, config="-l eng --oem 3 --psm 11")


print(txt2)

# cv2.imshow('start', start)
cv2.imshow('end_w', end_w)
cv2.imshow('end_b', end_b)



cv2.waitKey()
