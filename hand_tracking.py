import cv2
import cvzone
from cvzone.HandTrackingModule import HandDetector
from pynput.keyboard import Controller, Key
from time import sleep

cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

keyboard = Controller()
clicked = False
text_display = ""

detector = HandDetector(detectionCon=0.8)

# Draw keyboard
def drawAll(img, buttonList):
    for button in buttonList:
        x, y = button.pos
        w, h = button.size

        cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 255), cv2.FILLED)
        cvzone.cornerRect(img, (x, y, w, h), 20, rt=2)

        cv2.putText(img, button.text, (x + 20, y + 50),
                    cv2.FONT_HERSHEY_PLAIN, 2, (255, 255, 255), 2)
    return img


# Draw text display
def drawTextDisplay(img, text):
    cv2.rectangle(img, (10, 10), (1270, 100), (50, 50, 50), cv2.FILLED)#draw the rectangle
    cv2.rectangle(img, (10, 10), (1270, 100), (100, 100, 100), 3)# draw rectangle boarder

    cv2.putText(img, text, (20, 60),
                cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 255), 3)#when tex is put then the position is

    # Cursor
    cursor_x = 20 + cv2.getTextSize(text, cv2.FONT_HERSHEY_PLAIN, 3, 3)[0][0] + 10 #for crouser distance betw two latter
    cv2.line(img, (cursor_x, 30), (cursor_x, 80), (0, 255, 0), 3)  #draw the crouser line 


# Button class
class Button():
    def __init__(self, pos, text, size=[85, 85]):
        self.pos = pos
        self.size = size
        self.text = text


# Keyboard layout
keys = [
    ["Q","W","E","R","T","Y","U","I","O","P"],
    ["A","S","D","F","G","H","J","K","L"],
    ["Z","X","C","V","B","N","M",",","⌫"],
    ["SPACE", "DEL"]
]

buttonList = []

# Create buttons
for i in range(len(keys)):
    for j, key in enumerate(keys[i]):

        if key == "SPACE":
            buttonList.append(Button([150, 100*i + 150], key, [400, 85]))

        elif key == "DEL":
            buttonList.append(Button([600, 100*i + 150], key, [200, 85]))

        elif key == "⌫":
            buttonList.append(Button([100*j + 50, 100*i + 150], key, [120, 85]))

        else:
            buttonList.append(Button([100*j + 50, 100*i + 150], key))


# Main loop
while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)#filp like mirror left->right
    hands, img = detector.findHands(img)# it detected the hand 

    # Draw UI
    drawTextDisplay(img, text_display)
    img = drawAll(img, buttonList)

    if hands:
        lmList = hands[0]["lmList"]  #for hand 21 points

        for button in buttonList:
            x, y = button.pos
            w, h = button.size

            if x < lmList[8][0] < x + w and y < lmList[8][1] < y + h:
               #for row hilights               #for colomn
                # Hover
                cv2.rectangle(img, (x-5, y-5), (x + w + 5, y + h + 5),
                              (175, 0, 175), cv2.FILLED)#for hilights
                cv2.putText(img, button.text, (x + 20, y + 65),
                            cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 255), 3)#for latter bigger

                l, _, _ = detector.findDistance(lmList[8][:2], lmList[12][:2], img)
        #check ditance betn two fingers
                if l < 50 and not clicked:
                
                    # Key actions
                    if button.text == "SPACE":
                        keyboard.press(Key.space)
                        text_display += " "#count++

                    elif button.text == "⌫":
                        keyboard.press(Key.backspace)
                        if len(text_display) > 0:
                            text_display = text_display[:-1]#cut the last latter

                    elif button.text == "DEL":
                        text_display = ""# cut all latters

                    else:
                        keyboard.press(button.text)#press lattters
                        keyboard.release(button.text)#then relese the laters 
                        text_display += button.text

                    # Limit text length (optional)
                    text_display = text_display[-50:]#capacity will be 50 latters

                    # Click effect
                    cv2.rectangle(img, (x, y), (x + w, y + h),
                                  (0, 0, 255), cv2.FILLED)  #if clicked then it will  red 
                    cv2.putText(img, button.text, (x + 20, y + 65),# then latter appers in red hilights
                                cv2.FONT_HERSHEY_PLAIN, 3, (255, 255, 255), 3)

                    clicked = True
                    sleep(0.15)#wait for 15 milisecounds for click


                if l > 60:  #if distance is gratter than 60 not press
                    clicked = False

    cv2.imshow("Virtual Keyboard", img)

    if cv2.waitKey(1) & 0xFF == ord('q'): # if i press q it will wait 1 milisecound then close programe
        break

cap.release()#off cemera
cv2.destroyAllWindows()#close all open cv programe