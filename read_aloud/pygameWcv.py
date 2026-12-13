import math
import pygame
import colorsys
import cv2 
import numpy as np
import json
import pytesseract
from gtts import gTTS 
import os

# Files are found next to this script, wherever it is run from
HERE = os.path.dirname(os.path.abspath(__file__))

def play(path):
    os.system('"' + path + '"')

pytesseract.pytesseract.tesseract_cmd = 'C:/Program Files/Tesseract-OCR/tesseract.exe'


color_data = json.load(open(os.path.join(HERE, "data.json"), "r"))[0]


CAMERA_SRC = 1
SCREEN = (700, 260)
PADDING = 20


# create a text surface object,
# on which text is drawn on it.


path = [(0,0,0,0), (0,0,0,0), (0,0,0,0)]    #Start, corner, end
startFrame = []      
is_capturing = False

class Slider:
    ALL = []

    def __init__(self, x, y, bar, dot, label, start_value = 0, max_val = 1):

        self.x, self.y = x, y
        self.p = start_value   # ensure this range is between 0 and 1
        self.max_val = max_val
        self.bar = bar
        self.dot = dot
        self.dot_rect = self.dot.get_rect(center = (self.x + int(self.bar.get_width() * self.p), self.y))
        self.moving = False
        self.text = font.render(str(self.p * self.max_val), True, (0,0,0))
        self.label = font.render(label, True, (0,0,0))

        Slider.ALL.append(self)


    def draw(self, screen):
        screen.blit(self.bar, self.bar.get_rect(center = (self.x + self.bar.get_width() / 2, self.y)))
        screen.blit(self.dot, self.dot_rect)
        screen.blit(self.text, self.text.get_rect(topleft = (self.x + self.bar.get_width() + 10, self.y - self.text.get_height()/2)))
        screen.blit(self.label, self.label.get_rect(topright = (self.x - 15, self.y - self.text.get_height()/2)))


    def update(self):
        if self.moving:
            x, _ = pygame.mouse.get_pos()

            if x <= self.x:
                self.p = 0

            elif x >= self.x + self.bar.get_width():
                self.p = 1
            else:

                self.p = (x - self.x) / self.bar.get_width()

            self.dot_rect = self.dot.get_rect(center = (self.x + int(self.bar.get_width() * self.p), self.y))

        self.text = font.render(str(round(self.p  * self.max_val, 2)), True, (0,0,0))


 
def hsv2rgb(h,s,v):
    return tuple(round(i * 255) for i in colorsys.hsv_to_rgb(h,s,v))


def exit():
    pygame.quit()
    cap.release()
    cv2.destroyAllWindows()
    mask_l = {"h": h1.p, "s":s1.p, "v":v1.p}
    mask_u = {"h": h2.p, "s":s2.p, "v":v2.p}
    


    json.dump([{"mask_l":mask_l, "mask_u": mask_u, "a_min":min_area.p, "circle":circle.p}], open(os.path.join(HERE, "data.json"), "w"), indent=2)



# def process_image():
    

if __name__ == '__main__':

    pygame.init()  # Initialize pygame
    pygame.display.set_caption('CV Debug Menu')

    font = pygame.font.Font('freesansbold.ttf', 30)
 

    # Set game screen
    screen = pygame.display.set_mode(SCREEN)

    clock = pygame.time.Clock()

    cap = cv2.VideoCapture(CAMERA_SRC)

    bar = pygame.image.load(os.path.join(HERE, "assets", "bar.png")).convert_alpha()
    dot = pygame.image.load(os.path.join(HERE, "assets", "dot.png")).convert_alpha()



    h1 = Slider(80,100, bar, dot, "H_L", color_data["mask_l"]['h'], 360)
    s1 = Slider(80,140, bar, dot, "S_L", color_data["mask_l"]['s'], 100)
    v1 = Slider(80,180, bar, dot, "V_L", color_data["mask_l"]['v'], 100)

    h2 = Slider(450,100, bar, dot, "H_U", color_data["mask_u"]['h'], 360)
    s2 = Slider(450,140, bar, dot, "S_U", color_data["mask_u"]['s'], 100)
    v2 = Slider(450,180, bar, dot, "V_U", color_data["mask_u"]['v'], 100)

    min_area = Slider(80,220, bar, dot, "A_MIN",color_data["a_min"], max_val= 500)
    circle = Slider(450,220, bar, dot, "Circle", color_data["circle"], max_val= 2)





    while cap.isOpened(): 

        # Reset the screen
        screen.fill([255, 255, 255])  

        # Draw the HSV Color rectangles to the GUI
        pygame.draw.rect(screen, (0,0,0), (75,15,180,60))
        pygame.draw.rect(screen, (0,0,0), (445,15,180,60))

        pygame.draw.rect(screen, hsv2rgb(h1.p, s1.p, v1.p), (80,20,170,50))
        pygame.draw.rect(screen, hsv2rgb(h2.p, s2.p, v2.p), (450,20,170,50))

        # Update slider values (if they are being dragged) and draw to GUI
        for slider in Slider.ALL:
            slider.update()
            slider.draw(screen)

        # Update pygame display
        clock.tick(60)
        pygame.display.update()  


        mask_lower = np.array([180 * h1.p, 255 * s1.p, 255 * v1.p], np.uint8) 
        mask_upper = np.array([180 * h2.p, 255 * s2.p, 255 * v2.p], np.uint8)    

        ret, source = cap.read()

        frame = cv2.cvtColor(source, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(frame, mask_lower, mask_upper) 

        contours, hierarchy = cv2.findContours(mask, 
                                           cv2.RETR_TREE, 
                                           cv2.CHAIN_APPROX_SIMPLE) 


        mask = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)

        x, y, w, h = 0,0,0,0
        for pic, contour in enumerate(contours): 
            area = cv2.contourArea(contour) 
            perimeter = cv2.arcLength(contour, True)
            if(perimeter < (2 + circle.p * 2) * math.sqrt(3.2 * area) and perimeter > (2 - circle.p * 2) * math.sqrt(3.2 * area) and area > min_area.p * 500): 
                x, y, w, h = cv2.boundingRect(contour) 
                # frame = cv2.circle(frame, (x + int(w/2), y + int(h/2)),  
                #                         min(w,h),  
                #                         (0, 0, 255), 2) 
                
                mask = cv2.circle(mask, (x + int(w/2), y + int(h/2)),  
                                        min(w,h),  
                                        (0, 0, 255), 2) 
                
        if is_capturing:
            path[2] = (x,y, w, h)

            if x > path[1][0] and y > path[1][1]:
                path[1] = (x, y, w, h)


        cv2.imshow("source", source)
        cv2.imshow("masked", mask)

        if len(startFrame) != 0 and not is_capturing       :
            cv2.imshow("capture", startFrame)




        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                exit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    exit()
                if event.key ==pygame.K_s:  # Get the initial frame of a capture (S)
                    path = [(x,y, w, h), (0,0,0,0), (0,0,0,0)]
                    startFrame = None
                    startFrame = source
                    is_capturing = True

                if event.key ==pygame.K_e:  # Get the final frame of a capture (E)
                    is_capturing = False

                    # for pts in path:
                    #     x, y, w, h = pts
                    #     startFrame = cv2.circle(startFrame, (x + int(w/2), y + int(h/2)), min(w,h), (0, 0, 255), 2) 
                    start = path[0]
                    end = path[2]

                    startFrame = startFrame[(min(start[1], end[1])- PADDING):(max(start[1], end[1]) + PADDING), (min(start[0], end[0]) - PADDING):(max(start[0], end[0])+ PADDING)]

                    print(path) 
                    captured_text = pytesseract.image_to_string(startFrame, config="-l eng --oem 3 --psm 11")
                    speech = gTTS(text=captured_text, lang='en', slow=False)

                    speech.save(os.path.join(HERE, "audio", "audio.mp3"))
  
                    # Playing the converted file 
                    play(os.path.join(HERE, "audio", "audio.mp3")) 

            # elif event.type == pygame.KEYUP:
            #     if event.key == pygame.K_SPACE:
            #         # path[2] = (x,y)
            #         is_capturing = False

            #         # for pts in path:
            #         #     x, y, w, h = pts
            #         #     startFrame = cv2.circle(startFrame, (x + int(w/2), y + int(h/2)), min(w,h), (0, 0, 255), 2) 
            #         start = path[0]
            #         end = path[2]

            #         startFrame = startFrame[(min(start[1], end[1])- PADDING):(max(start[1], end[1]) + PADDING), (min(start[0], end[0]) - PADDING):(max(start[0], end[0])+ PADDING)]

            #         print(path)    

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse = pygame.mouse.get_pos()
                for slider in Slider.ALL:
                    if slider.dot_rect.collidepoint(mouse):
                        slider.moving = True

            elif event.type == pygame.MOUSEBUTTONUP:
                for slider in Slider.ALL:
                    slider.moving = False
                        


         