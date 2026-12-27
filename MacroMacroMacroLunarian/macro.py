from pynput import keyboard
import pygetwindow as gw
import time
import winsound
import cv2
import pyautogui
import pydirectinput


class Macro:
    def __init__(self, detector):
        self.detector = detector
        self.previous_race = None
        self.confirm_frames = 0
        self.consecutive_frames = 0
        self.candidate_race = None
        self.reroll_start = None
        self.state = "PAUSED"
        self.spin_count = 0
        self.max_spins = 1000
        self.click_time = None

    def on_press(self, key):
        if key == keyboard.Key.f6 and self.state == "PAUSED":
            self.state = "READY"
            print(self.state)

        elif key == keyboard.Key.f7 and self.state != "STOPPED":
            self.state = "PAUSED"
            print(self.state)

        elif key == keyboard.Key.f8:
            self.state = "STOPPED"
            print(self.state)

    def is_focused(self):
        currentwindow = gw.getActiveWindow()
        return currentwindow is not None and currentwindow.title == "Roblox"

    def update_streak(self, best_race):
        if best_race == self.candidate_race:
            self.consecutive_frames += 1
        else:
            self.consecutive_frames = 1
            self.candidate_race = best_race

    def check_timeout(self, best_race, img):
        if (
            self.state in ("ROLLING", "CONFIRMING")
            and self.click_time is not None
            and time.perf_counter() - self.click_time >= 15
        ):
            if (
                self.state == "ROLLING"
                and best_race == "Unknown"
                and self.consecutive_frames >= 5
                and self.detector.detect_confirmation() < 0.90
            ):
                print("YOOO CHECK GAME MIGHT BE LUNARIAN!!!")
                winsound.Beep(1000, 1000)

                timestamp = time.strftime("%Y%m%d_%H%M%S")
                cv2.imwrite(f"potential_lunarian_{timestamp}.png", img)

            else:
                print("Reroll timed out. Check game")

            if self.state != "STOPPED":
                self.state = "PAUSED"

            self.click_time = None

    def handle_reroll(self, best_race):
        if (
            self.state == "READY"
            and best_race in self.detector.templates
            and best_race != "Cyborg"
            and self.consecutive_frames >= 5
            and self.spin_count < self.max_spins
        ):
            self.state = "ROLLING"
            print("Moving mouse...")

            pydirectinput.moveTo(954, 134)
            time.sleep(0.5)

            print("Position:", pyautogui.position())

            if self.state == "ROLLING" and self.is_focused():
                print("Clicking...")
                pyautogui.click()
                self.click_time = time.perf_counter()
                print("Click sent")
                self.spin_count += 1

                print(f"Spin: {self.spin_count}/{self.max_spins}")

    def handle_cyborg(self, best_race):
        if (
            self.state == "READY"
            and best_race == "Cyborg"
            and self.consecutive_frames >= 5
            and self.spin_count < self.max_spins
        ):
            self.state = "CONFIRMING"
            self.confirm_frames = 0
            print("Cyborg detected. Waiting for confirmation menu")

            pydirectinput.moveTo(954, 134)
            time.sleep(0.5)

            if self.state == "CONFIRMING" and self.is_focused():
                pyautogui.click()
                self.click_time = time.perf_counter()

            elif self.state == "CONFIRMING":
                self.state = "PAUSED"
                return

        if self.state == "CONFIRMING":
            confirm_score = self.detector.detect_confirmation()

            if confirm_score >= 0.90:
                self.confirm_frames += 1
            else:
                self.confirm_frames = 0

            if self.confirm_frames == 5:
                print("Cyborg confirmation detected")

                for attempt in range(3):
                    if self.state != "CONFIRMING":
                        return

                    if not self.is_focused() or self.spin_count >= self.max_spins:
                        self.state = "PAUSED"
                        return

                    pydirectinput.moveTo(1103, 561)
                    time.sleep(0.5)

                    if self.state != "CONFIRMING":
                        return

                    if not self.is_focused():
                        self.state = "PAUSED"
                        return

                    if self.detector.detect_confirmation() < 0.90:
                        self.state = "PAUSED"
                        print("Confirmation menu unexpectedly disappeared.")
                        return

                    print(f"Confirmation attempt {attempt + 1}/3")
                    pyautogui.click()
                    time.sleep(1)

                    if self.state != "CONFIRMING":
                        return

                    if not self.is_focused():
                        self.state = "PAUSED"
                        return

                    if self.detector.detect_confirmation() < 0.90:
                        self.state = "ROLLING"
                        self.click_time = time.perf_counter()
                        self.spin_count += 1
                        self.confirm_frames = 0

                        print(f"Spin: {self.spin_count}/{self.max_spins}")
                        return

                self.state = "PAUSED"
                self.click_time = None
                self.confirm_frames = 0
                print("Cyborg confirmation failed after 3 attempts.")

    def handle_race_change(self, best_race, best_score):
        if best_race != self.previous_race and self.consecutive_frames >= 5:
            print(f"{best_race} : {best_score:.4f}")

            if best_race == "Unknown" and self.previous_race in self.detector.templates:
                self.reroll_start = time.perf_counter()

            elif best_race in self.detector.templates and self.reroll_start is not None:
                duration = time.perf_counter() - self.reroll_start
                print(f"Reroll duration: {duration:.3f} seconds")
                self.reroll_start = None

                if self.state == "ROLLING":
                    self.click_time = None

                    if self.spin_count >= self.max_spins:
                        self.state = "PAUSED"
                        print("Spin limit reached!")
                    else:
                        self.state = "READY"

            self.previous_race = best_race

    def run(self):
        listener = keyboard.Listener(on_press=self.on_press)
        listener.start()

        while self.state != "STOPPED":
            if (
                self.state in ("READY", "ROLLING", "CONFIRMING")
                and not self.is_focused()
            ):
                self.state = "PAUSED"
                print("Roblox lost focus. Macro paused.")

            best_race, best_score, img = self.detector.detect_race()

            self.update_streak(best_race)
            self.check_timeout(best_race, img)
            self.handle_race_change(best_race, best_score)
            self.handle_cyborg(best_race)
            self.handle_reroll(best_race)

            cv2.imshow("Race Detection", img)

            if cv2.waitKey(25) & 0xFF == ord("q"):
                break

        listener.stop()
        cv2.destroyAllWindows()