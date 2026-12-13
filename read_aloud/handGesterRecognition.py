import math
import cv2
import mediapipe as mp
import pytesseract
from gtts import gTTS 
import os

# Files are found next to this script, wherever it is run from
HERE = os.path.dirname(os.path.abspath(__file__))

def play(path):
    os.system('"' + path + '"')

pytesseract.pytesseract.tesseract_cmd = 'C:/Program Files/Tesseract-OCR/tesseract.exe'


PADDING = 20

# Rewrite this code
class handDetector():
    def __init__(self,mode=False,maxHands=1,modelComplexity=1,detectionCon=0.5,trackCon = 0.5):
        self.mode = mode
        self.maxHands = maxHands
        self.modelComplex = modelComplexity
        self.detectionCon = detectionCon
        self.trackCon = trackCon

        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(self.mode,self.maxHands,self.modelComplex,self.detectionCon,self.trackCon)
        self.mpDraw = mp.solutions.drawing_utils

    def findHands(self,img,draw=True):
        # img = cv2.flip(img,1)
        imgRGB = cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(imgRGB)
        #print(results.multi_hand_landmarks)

        if self.results.multi_hand_landmarks:
            for i, handlms in enumerate(self.results.multi_hand_landmarks):   
                '''
                
                    '''
                match i:
                    case 4: 
                        print("thumb_tip", handlms)
                if draw:
                    self.mpDraw.draw_landmarks(img,handlms,self.mpHands.HAND_CONNECTIONS)

        return img
    
    def findPosition(self,img,handNo=0,draw=True):
        
        lmlist = []
        # img = cv2.flip(img,1)
        imgRGB = cv2.cvtColor(img,cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(imgRGB)

        if self.results.multi_hand_landmarks:
            myHand=self.results.multi_hand_landmarks[handNo]

            for id,lm in enumerate(myHand.landmark):
                h,w,c = img.shape
                cx,cy = int(lm.x*w),int(lm.y*h)
                #print(id,cx,cy)
                lmlist.append([id,cx,cy])
                if draw:
                    img = cv2.circle(img,(cx,cy),5,(255,0,255),cv2.FILLED)

        return lmlist, img
    

class ImageCapturer:
    def __init__(self):
        self.image = None
        self.s = None   # Start index
        self.e = None   # End index
        self.corner = None
        self.capturing = False
        self.num = 0

    def is_capturing(self, dot):
        #Escape if no hand is found
        if dot == None or dot < 0: return False

        # Draw point if gester matches capture gester
        return dot < 0.80 and (pos[8][1] > pos[4][1] or pos[8][2] < pos[4][2])

    def update(self, image, index_pt, dot):
        if self.is_capturing(dot):
            # Save the first frame on first detection
            if not self.capturing:
                self.capturing = True
                self.image = image
                self.s = index_pt

            # Still capturing image
            else:   #TODO make checks for if this is really the corner
                self.corner = index_pt

        # Check if ending a capture
        elif self.capturing:
            self.capturing = False
            self.e = index_pt

            # self.image = cv2.circle(self.image,self.s,5,(0,0,0),cv2.FILLED)
            # self.image = cv2.circle(self.image,self.e,5,(255,0,255),cv2.FILLED)
            self.process()

            


    def process(self):

        try:
            self.image = self.image[(min(self.s[1], self.e[1])- PADDING):(max(self.s[1], self.e[1]) + PADDING), (min(self.s[0], self.e[0]) - PADDING):(max(self.s[0], self.e[0])+ PADDING)]
            self.image = cv2.cvtColor(self.image,cv2.COLOR_BGR2GRAY) 
            self.image = cv2.resize(self.image, dsize =(0,0), fx=3, fy=3, interpolation = cv2.INTER_LINEAR_EXACT)


            # self.image = cv2.cvtColor(self.image,cv2.COLOR_BGR2GRAY) 
            # self.image = cv2.adaptiveThreshold(self.image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 115, 1) 


            cv2.imshow("cropped_cap", self.image)

            captured_text = pytesseract.image_to_string(self.image, config="-l eng --oem 3S --psm 4")

            print(captured_text)
            if captured_text != "":
                speech = gTTS(text=captured_text, lang='en', slow=False)

                speech.save(os.path.join(HERE, "audio", "audio" + str(self.num) + ".mp3"))

                # Playing the converted file 
                play(os.path.join(HERE, "audio", "audio" + str(self.num) + ".mp3"))
                self.num+=1

            else:
                # speech = gTTS(text="Failed to find text", lang='en', slow=False)

                # speech.save("audio\\fail.mp3") 

                # Play failed audio
                play(os.path.join(HERE, "audio", "fail.mp3"))

        except:
            # Playing hand audio
            play(os.path.join(HERE, "audio", "frame.mp3"))




path = []
h = handDetector()

cap = cv2.VideoCapture(1)
finder = ImageCapturer()

while(cap.isOpened()):
    ret, source = cap.read()
    # source = cv2.rotate(source, cv2.ROTATE_90_CLOCKWISE)

    pos, _ = h.findPosition(source, draw = False)

    dot, pt = None, None
    if len(pos) != 0:
       ### Index_tip:8, Index_joint:7, Thumb_tip:4, Thumb_joint:3

        # Draw index line
        source = cv2.line(source, (pos[8][1], pos[8][2]), (pos[7][1], pos[7][2]), (255,0,0), 5)

        # Draw thumb line
        source = cv2.line(source, (pos[4][1], pos[4][2]), (pos[3][1], pos[3][2]), (0,255,0), 5)

        # Find the directional vectors of the joints 
        v1 = (pos[8][1] - pos[7][1], pos[8][2] - pos[7][2])
        v2 = (pos[4][1] - pos[3][1], pos[4][2] - pos[3][2])

        # Convert to unit vectors
        m1 = math.sqrt(v1[1] * v1[1] + v1[0] * v1[0])
        m2 = math.sqrt(v2[1] * v2[1] + v2[0] * v2[0])

        v1 = (v1[0] / m1, v1[1] / m1)
        v2 = (v2[0] / m2, v2[1] / m2)

        # Find dot product
        dot = (v1[0] * v2[0] + v1[1] * v2[1])
        if v2[0] > 0:
            dot *= -1

        pt = (pos[8][1], pos[8][2])

        # # # Draw point if gester matches capture gester
        # if dot < 0.75 and (pos[8][1] > pos[4][1] or pos[8][2] < pos[4][2]): # FOR RIGHT HANDS ONLY
        #     path.append(pt)

    finder.update(source, pt, dot)

    # for pt in path:
    #     source = cv2.circle(source,pt,5,(255,0,255),cv2.FILLED)

    cv2.imshow("source", source)

    key = cv2.waitKey(10)

    if key == 27: # exit on ESC
        break