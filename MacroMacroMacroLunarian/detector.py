import cv2  
import numpy as np


class Detector:
    def __init__(self, sct):
        self.sct = sct
        self.monitor = {"top": 40, "left": 660, "width": 600, "height": 80}
        self.templates = {
            "Human" : cv2.imread('templates/human.png', cv2.IMREAD_GRAYSCALE),
            "Skypian" : cv2.imread('templates/skypian.png', cv2.IMREAD_GRAYSCALE),
            "Mink" : cv2.imread('templates/mink.png', cv2.IMREAD_GRAYSCALE),
            "Cyborg" : cv2.imread('templates/cyborg.png', cv2.IMREAD_GRAYSCALE),
            "Fishman" : cv2.imread('templates/fishman.png', cv2.IMREAD_GRAYSCALE),
            "Vampire"  : cv2.imread('templates/vampire.png', cv2.IMREAD_GRAYSCALE)
        }
        self.cyborg_confirm = cv2.imread('templates/cyborg_confirm.jpg', cv2.IMREAD_GRAYSCALE)
        self.confirm_monitor = {"top": 485, "left": 640, "width": 640, "height": 55}

    def capture(self, region):
        img = np.array(self.sct.grab(region))
        grayimg = cv2.cvtColor(img, cv2.COLOR_BGRA2GRAY)
        return img, grayimg

    def detect_race(self):
        img, grayimg = self.capture(self.monitor)
        best_score = -1.0
        best_race = None
        for race, template in self.templates.items():
            res = cv2.matchTemplate(grayimg, template, cv2.TM_CCOEFF_NORMED)
            min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(res)
            if max_val > best_score:
                best_score = max_val
                best_race = race

        
        if best_score < 0.95:
            best_race = "Unknown"

        return best_race, best_score, img

    def detect_confirmation(self):
        confirm_img, confirm_gray = self.capture(self.confirm_monitor)

        res = cv2.matchTemplate(confirm_gray, self.cyborg_confirm, cv2.TM_CCOEFF_NORMED)
        _, confirm_score, _, _ = cv2.minMaxLoc(res)

        return confirm_score