import math
import cv2
import pytesseract

pytesseract.pytesseract.tesseract_cmd = 'C:/Program Files/Tesseract-OCR/tesseract.exe'


PADDING = 20
MIN_CONF = 40
NUM_BINS_PER_ROW = 14


WIDTH, HEIGHT  = 480, 640

class Word():
    def __init__(self, x, y, w, h, string, confidence):   # Maybe add time too??
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.string = string
        self.confidence = confidence

        self.error = 20

    def compare(self, x, y, w, h, text):
        if x - self.error <= self.x <= x + self.error and y - self.error <= self.y <= y + self.error:
            return True

        return False

    def draw(self, dst):
        return cv2.rectangle(dst, (x, y), (x + w, y + h), (255, 0, 0), 2)
        


cap = cv2.VideoCapture(1)

words = {}  # Hashing on string value, but change in future


bins = [[[] for i in range(int(WIDTH / NUM_BINS_PER_ROW) - 1)] for j in range(int(HEIGHT / NUM_BINS_PER_ROW) - 1) ]

# Index as row, col

# Hash on location?
# split screen into sectors, have n lists that each correspond to a sector (then can compare confidence based on location)

while(cap.isOpened()):
    ret, source = cap.read()
    source = cv2.rotate(source, cv2.ROTATE_90_CLOCKWISE)

    text = pytesseract.image_to_string(source)

    
    d = pytesseract.image_to_data(source, output_type=pytesseract.Output.DICT)

# Overlay seen words
    # for k in words.keys():
    #     for word in words[k]:
    #         # print(word)
    #         source = cv2.rectangle(source, (word.x, word.y), (word.x + word.w, word.y + word.h), (255,0, 0), 2)


    n_boxes = len(d['text'])
    for i in range(n_boxes):
        if int(d['conf'][i]) > MIN_CONF:
            (x, y, w, h) = (d['left'][i], d['top'][i], d['width'][i], d['height'][i])

            bin_row = math.floor(x / int(WIDTH / NUM_BINS_PER_ROW))

            bin_col = math.floor(y / int(HEIGHT / NUM_BINS_PER_ROW))
            print(bin_row, bin_col)

            if not d['text'][i] in words:
                words[d['text'][i]] = []
            
            seen = False
            for other in words[d['text'][i]]:
                if other.compare(x, y, w, h, d['text'][i]):
                    seen = True

            if not seen:
                words[d['text'][i]].append(Word(x, y, w, h, d['text'][i], d['conf'][i]))

            source = cv2.rectangle(source, (x, y), (x + w, y + h), (0, 255, 0), 2)

    for i in range(len(bins[0])):

        cource = cv2.line(source, (i * int(WIDTH / NUM_BINS_PER_ROW), 0), (i * int(WIDTH / NUM_BINS_PER_ROW), HEIGHT), (0,0,255), 1)
        cource = cv2.line(source, (0, i * int(HEIGHT / NUM_BINS_PER_ROW)), (WIDTH, i * int(HEIGHT / NUM_BINS_PER_ROW)), (0,0,255), 1)



    cv2.imshow("source", source)

    key = cv2.waitKey(20)

    if key == 27: # exit on ESC

        # for w in words.keys():
        #     print(w,":",  len(words[w]) )

        break