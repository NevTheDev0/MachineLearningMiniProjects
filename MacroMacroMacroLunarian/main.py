import mss
from detector import Detector
from macro import Macro

if __name__ == "__main__":
    with mss.MSS() as sct:
        detector = Detector(sct)
        macro = Macro(detector)

        macro.run()