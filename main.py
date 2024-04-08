import cv2
import numpy as np

k = w=np.asarray([[0,-1,0], [-1,2,-1],[0,-1,0]], dtype=np.uint8)
# 480 x 640


def is_eye(frame, i, x, y,w,h):
#and 3 >= w / h >= 1 and 100 >= w >= 20 


    cv2.putText(frame,str(i), (int(x + (w/2)),int(y + (h/2))), cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,0),2)
    cv2.rectangle(frame, (x, y), (x + w, y + h), (255,0, 0), 2)
    x = min(max(0, x - w), 640)
    y = min(max(0, x - h), 480)

    
    subframe = frame[y:min(y + 2 * h, 480), x:min(x + 2 * w, 640)]

    avg_color_per_row = np.average(subframe, axis=0)
    avg_color = np.average(avg_color_per_row, axis=0)
    
    # print(i, avg_color)

    if  w >= h  and 100 >= w >= 20 : # (avg_color[0] >= 50):
        cv2.imshow('eye', subframe)
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0,0, 255), 2)
        return True
    return False

cv2.namedWindow("preview")
vc = cv2.VideoCapture(0)

if vc.isOpened(): # try to get the first frame
    rval, frame = vc.read()
else:
    rval = False

TICK_REFRESH = 20
tick = 0
x_start = 0
y_start = 0
contours = []

while rval:
    # Stores colors as [B,G,R] ?
    tick += 1
    print(len(frame[0]))
    
    gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)

    # frame = cv2.filter2D(frame, -1,k, borderType=cv2.BORDER_CONSTANT)

    # frame = cv2.adaptiveThreshold(frame,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY,11,2)

    blur = cv2.GaussianBlur(gray,(5,5),0)
    blur = cv2.Laplacian(blur,cv2.CV_16S)
    blur = cv2.convertScaleAbs(blur)
    _,thresh = cv2.threshold(blur,0,255,cv2.THRESH_BINARY+cv2.THRESH_OTSU)
    thresh = cv2.GaussianBlur(thresh,(5,5),0)

    if tick == TICK_REFRESH:
        contours, _ = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=lambda x: cv2.contourArea(x), reverse=True)


    img = cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR)  #add this line
    rows, cols, _ = frame.shape

    i = 0

    cv2.rectangle(frame, (100, 100), (500, 400), (0, 255, 0), 2)

   
    for cnt in contours:
        (x, y, w, h) = cv2.boundingRect(cnt)

        cv2.drawContours(frame, [cnt], -1, (0, 0, 255), 3)

        

    #  and 
        if 100 <= y <= 400 and 100 <= x <= 500 :
            is_eye(frame,i,x,y,w,h)
            # cv2.line(img, (x + int(w/2), 0), (x + int(w/2), rows), (0, 255, 0), 2)
            

            if tick == TICK_REFRESH:
                
                x_start = x
                y_start = y
                print(x_start,y_start)

        # cv2.line(img, (x + int(w/2), 0), (x + int(w/2), rows), (0, 255, 0), 2)
        # cv2.line(img, (0, y + int(h/2)), (cols, y + int(h/2)), (0, 255, 0), 2)
        # break
           
            
        if i == 10:
            # roi = frame[x: x+w, y: y+w]
            # rows, cols, _ = roi.shape
            # gray_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            # gray_roi = cv2.GaussianBlur(gray_roi, (7, 7), 0)

            
            break
        i += 1


            #[x_start:x_start + 200, y_start:y_start + 200]
  

    if tick == TICK_REFRESH:
        tick = 0
    

    subframe = frame[min(y_start, 400):y_start + 200, min(x_start, 400):x_start + 200]
    cv2.imshow("preview", frame)
    rval, frame = vc.read()
    key = cv2.waitKey(20)
    if key == 27: # exit on ESC
        break

vc.release()
cv2.destroyWindow("preview")
