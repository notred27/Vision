import math
import sys
import cv2
import numpy as np
import pytesseract

pytesseract.pytesseract.tesseract_cmd = 'C:/Program Files/Tesseract-OCR/tesseract.exe'


PADDING = 20
MIN_CONF = 80
NUM_BINS_PER_ROW = 4


WIDTH, HEIGHT  = 480, 640

class Word():
    def __init__(self, x, y, w, h, string, confidence):   # Maybe add time too??
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.string = string
        self.confidence = confidence
        self.decay = 3
        self.error = 40

    def compare(self, x, y, w, h, text):
        if x - self.error <= self.x <= x + self.error and y - self.error <= self.y <= y + self.error:
            self.x = x
            self.y = y
            return True

        return False

    def draw(self, dst):
        dst = cv2.circle(dst, (self.x, self.y), 40, (0,0,255),1) #
        return cv2.rectangle(dst, (self.x, self.y), (self.x + self.w, self.y + self.h), (255, 0, 0), 2)
        

class ROI():
    def __init__(self, x, y, w, h, row, col):   # Maybe add time too??
        self.x = x
        self.y = y
        self.w = w
        self.h = h

        self.row = row
        self.col = col

        self.decay = 2
        self.error = 0.5

    def compare(self, x, y, w, h, row, col):
        if w * self.error + w >= self.w >= w - (w * self.error) and h * self.error + h >= self.h >= h - (h * self.error):
            self.x = x
            self.y = y
            self.w = w
            self.h = h

            self.decay += 2

            bins[self.row][self.col].remove(self)
            self.row = row
            self.col = col
            bins[row][col].append(self)
            

            return True
        
        if w <= self.w and h <= self.h and x > self.x and y > self.y:
            # Other ROI is inside this ROI
            return True

        return False

    def draw(self, dst):
        # dst = cv2.circle(dst, (self.x, self.y), 40, (0,0,255),1) #
        return cv2.rectangle(dst, (self.x, self.y), (self.x + self.w, self.y + self.h), (255, 0, 0), 2)





words = {}  # Hashing on string value, but change in future


bins = [[[] for i in range(int(WIDTH / NUM_BINS_PER_ROW) - 1)] for j in range(int(HEIGHT / NUM_BINS_PER_ROW) - 1) ]

# Index as row, col

# Hash on location?
# split screen into sectors, have n lists that each correspond to a sector (then can compare confidence based on location)

def add_words(source):
    d = pytesseract.image_to_data(source, output_type=pytesseract.Output.DICT)

    for row in bins:
        for words in row:
            for word in words:
                word.decay -= 1

                if word.decay == 0:
                    words.remove(word)
                source = word.draw(source)

    n_boxes = len(d['text'])
    for i in range(n_boxes):
        if int(d['conf'][i]) > MIN_CONF and d['width'][i] < WIDTH * 3 / 4 and d['height'][i] < HEIGHT * 3 / 4:
            (x, y, w, h) = (d['left'][i], d['top'][i], d['width'][i], d['height'][i])

            # Fin the corresponding bin for each word
            bin_row = math.floor(x / int(WIDTH / NUM_BINS_PER_ROW))
            bin_col = math.floor(y / int(HEIGHT / NUM_BINS_PER_ROW))
            # print(bin_row, bin_col)

            # if not d['text'][i] in words:
            #     words[d['text'][i]] = []
            
            seen = False
            
            for i in range(max(bin_row - 1, 0),min(bin_row + 1, NUM_BINS_PER_ROW), 1):
                for j in range( max(bin_col - 1, 0),min(bin_col + 1, NUM_BINS_PER_ROW), 1):
                    for other in bins[i][j]:
                        if other.compare(x, y, w, h, d['text'][i]):
                            other.decay += 1
                            seen = True



            if not seen:
                # words[d['text'][i]].append(Word(x, y, w, h, d['text'][i], d['conf'][i]))
                bins[bin_row][bin_col].append(Word(x, y, w, h, d['text'][i], d['conf'][i]))

            # add check for if the word switched bins
                source = cv2.rectangle(source, (x, y), (x + w, y + h), (0, 255, 0), 2)
                
    return source

# HSV Value masks for blue object
mask_lower = np.array([90, 98, 65], np.uint8) 
mask_upper = np.array([121, 250, 250], np.uint8) 

def capture_blue_roi(source):
    frame = cv2.cvtColor(source, cv2.COLOR_BGR2HSV)

    mask = cv2.inRange(frame, mask_lower, mask_upper) 

    contours, hierarchy = cv2.findContours(mask, 
                                        cv2.RETR_TREE, 
                                        cv2.CHAIN_APPROX_SIMPLE) 

    x, y, w, h = None, None, None, None

    mask = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)

    for row in bins:
        for rois in row:
            for roi in rois:
                roi.decay -= 1

                if roi.decay == 0:
                    rois.remove(roi)
                source = roi.draw(source)


    for pic, contour in enumerate(contours): 
        area = cv2.contourArea(contour) 
        if(area > 100): 
            x, y, w, h = cv2.boundingRect(contour) 

            # Fin the corresponding bin for each roi
            bin_row = math.floor(x / int(WIDTH / NUM_BINS_PER_ROW))
            bin_col = math.floor(y / int(HEIGHT / NUM_BINS_PER_ROW))

            # Deaw circle around ROI
            # source = cv2.circle(source, (x + int(w/2), y + int(h/2)),  
            #                         min(w,h),  
            #                         (0, 0, 255), 2) 
            seen = False
            
            for i in range(max(bin_row - 1, 0),min(bin_row + 1, NUM_BINS_PER_ROW), 1):
                for j in range( max(bin_col - 1, 0),min(bin_col + 1, NUM_BINS_PER_ROW), 1):
                    for other in bins[i][j]:
                        if other.compare(x, y, w, h, bin_row, bin_col):
                            

                            seen = True



            if not seen:
                bins[bin_row][bin_col].append(ROI(x, y, w, h, bin_row, bin_col))
            # mask = cv2.circle(mask, (x + int(w/2), y + int(h/2)),  
            #                         min(w,h),  
            #                         (0, 0, 255), 2) 
            
            # cv2.putText(frame, "Pointer", (x, y), 
            #             cv2.FONT_HERSHEY_SIMPLEX, 1.0, 
            #             (255, 0, 255))     

    # for pt in path:
    #     mask = cv2.circle(mask, (pt[0], pt[1]), 10, (255,0,0), 8)
    return source

def draw_SWT(source):
    rects, draw, chainBBs   = cv2.text.detectTextSWT(source, True)
    for rect in rects:
        x,y,w,h = rect
        cv2.rectangle(source, rect, (255,0,0), 2)
        # print(rect)
        cv2.circle(source, (int(rect[0] + rect[2] / 2), int(rect[1] + rect[3] / 2)), rect[2], (0,0,255), 2)

        # Make this into a graph epresentation, if there is any overlap from the "circle" radius to another ROI, then that is an edge in the graph
        # bounds = [(x,y), (x + w, y), (x,y + h), (x+w, y+h)]

        bin_row_start = math.floor(x / int(WIDTH / NUM_BINS_PER_ROW))
        bin_col_start = math.floor(y / int(HEIGHT / NUM_BINS_PER_ROW))
        
        bin_row_end = math.floor((x + w) / int(WIDTH / NUM_BINS_PER_ROW))
        bin_col_end = math.floor((y + h) / int(HEIGHT / NUM_BINS_PER_ROW))


        # print(bin_row_start, bin_col_start, bin_row_end, bin_col_end, math.floor(int(rect[2] / 2) / int(HEIGHT / NUM_BINS_PER_ROW)))

    

def draw_words(source):
    d = pytesseract.image_to_data(source, output_type=pytesseract.Output.DICT)

    for i in range(len(d['text'])):
        if int(d['conf'][i]) > MIN_CONF:
            x, y, w, h = d['left'][i], d['top'][i], d['width'][i], d['height'][i]

            cv2.rectangle(source, (x, y), (x+w, y+h), (255,0,0), 2)

    
def draw_gridlines(source):
    # Draw bin guidelines
    print("Bins", len(bins), len(bins[0]))
    for i in range(len(bins[0])):
        source = cv2.line(source, (i * int(WIDTH / NUM_BINS_PER_ROW), 0), (i * int(WIDTH / NUM_BINS_PER_ROW), HEIGHT), (0,0,255), 5)
        source = cv2.line(source, (0, i * int(HEIGHT / NUM_BINS_PER_ROW)), (WIDTH, i * int(HEIGHT / NUM_BINS_PER_ROW)), (0,0,255), 5)
        
        for j in range(len(bins[0])):
            source = cv2.putText(source, str(len(bins[i][j-1])), (i * int(WIDTH / NUM_BINS_PER_ROW), j * int(HEIGHT / NUM_BINS_PER_ROW)), cv2.FONT_HERSHEY_SIMPLEX, 1.0,  (255, 0, 255))

    return source


# FIXME reenable this for real time ocr
# while(cap.isOpened()):
#     ret, source = cap.read()
#     source = cv2.rotate(source, cv2.ROTATE_90_CLOCKWISE)



    # text = pytesseract.image_to_string(source)

    # source = add_words(source)    #TODO test word recognition

    # source = capture_blue_roi(source)
# Overlay seen words
    # for k in words.keys():
    #     for word in words[k]:
    #         # print(word)
    #         source = cv2.rectangle(source, (word.x, word.y), (word.x + word.w, word.y + word.h), (255,0, 0), 2)

#     # draw_words(source)
# source = src
# draw_SWT(source)

# # source = draw_gridlines(source)




# cv2.imshow("source", source)

# key = cv2.waitKey()

# if key == 27: # exit on ESC

#     # for w in words.keys():
#     #     print(w,":",  len(words[w]) )

#     # break
#     pass


def real_time_ocr():
    cap = cv2.VideoCapture(1)

    while(cap.isOpened()):
        ret, source = cap.read()
        source = cv2.rotate(source, cv2.ROTATE_90_CLOCKWISE)


    # text = pytesseract.image_to_string(source)

    # source = add_words(source)    #TODO test word recognition

    # source = capture_blue_roi(source)
# Overlay seen words
    # for k in words.keys():
    #     for word in words[k]:
    #         # print(word)
    #         source = cv2.rectangle(source, (word.x, word.y), (word.x + word.w, word.y + word.h), (255,0, 0), 2)

    # draw_words(source)
        draw_SWT(source)

# source = draw_gridlines(source)


        cv2.imshow("source", source)

        key = cv2.waitKey(1)

        if key == 27: # exit on ESC

            # for w in words.keys():
            #     print(w,":",  len(words[w]) )

            break


def image_ocr(path):
    src = cv2.imread(path)

    draw_SWT(src)
    src = draw_gridlines(src)

    cv2.imshow("img", cv2.resize(src, (int(len(src[0]) / 4), int(len(src) / 4))) )


    cv2.waitKey()   



# Read a photo if one is given, otherwise use the webcam
if len(sys.argv) > 1:
    image_ocr(sys.argv[1])
else:
    real_time_ocr()