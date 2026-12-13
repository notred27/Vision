# Vision

Computer vision experiments from spring 2024, working towards a tool that reads text aloud. You frame some text in front of a webcam, with your hand or a coloured marker, and the program crops that area, reads it with OCR and speaks it.

Built with Python, OpenCV, Tesseract OCR, MediaPipe and gTTS.

## How it works

1. **Find what you're pointing at.** Either MediaPipe tracks your hand, or an HSV colour mask tracks a coloured marker.
2. **Mark the area.** You trace from one corner of the text to the other.
3. **Read it.** The area is cropped, converted to greyscale and upscaled, then passed to Tesseract.
4. **Say it.** gTTS turns the text into speech and plays it. Short sounds play when nothing is found (`fail.mp3`) or the area can't be cropped (`frame.mp3`).

## Layout

```
read_aloud/        the two read-aloud prototypes
  audio/           sounds for "no text found" and "couldn't crop"
  assets/          slider graphics for the colour-marker version
  data.json        saved colour-marker settings
text_detection/    experiments with finding and reading text
early_tests/       first tracking and UI tests
notes/             links to the articles and papers I used
```

## Scripts

| Script | What it does |
|---|---|
| `read_aloud/handGesterRecognition.py` | The most complete version. Make an "L" with your thumb and index finger to start a capture, move your index finger to the opposite corner, then relax your hand. The area is read and spoken. |
| `read_aloud/pygameWcv.py` | The colour-marker version. A pygame window has sliders to tune the HSV mask, minimum area and roundness used to track the marker. Press **S** to start a capture and **E** to end it and read the text. The slider values are saved to `data.json`. |
| `text_detection/BoundText.py` | Finds and tracks text regions across webcam frames, drawing boxes around words. Give it an image path to run on a single photo instead, with a grid drawn over it. |
| `text_detection/SWT.py` | An attempt at the Stroke Width Transform, a way of finding text in natural images. Takes an image path. |
| `text_detection/getText.py` | Live OCR on the whole webcam frame, printed to the console. |
| `text_detection/fromScreenshot.py` | OCR on a photo after cleaning it up with thresholding. Takes an image path. |
| `early_tests/cvtest1.py`, `cvtest2.py` | Early tracking tests on a video file and on a webcam. |
| `early_tests/main.py` | An early contour-detection test. |
| `early_tests/kivy_main.py` | The start of a Kivy app with a camera view and a Capture button. |

## Setup

1. Install [Tesseract OCR](https://github.com/tesseract-ocr/tesseract). The scripts expect it at `C:/Program Files/Tesseract-OCR/tesseract.exe`, so change `tesseract_cmd` at the top of a script if yours is elsewhere.
2. Install the Python packages:

   ```
   pip install -r requirements.txt
   ```

3. Run a script, for example:

   ```
   python read_aloud/handGesterRecognition.py
   python text_detection/BoundText.py photo.jpg
   ```

Notes:

- Most scripts open camera `1`, which was a phone used as a webcam (DroidCam). Change `cv2.VideoCapture(1)` to `0` to use a built-in webcam.
- Speech needs an internet connection, because gTTS uses Google's text-to-speech service.
- Audio is played with `os.system`, so playback only works on Windows.
- Press **Esc** to quit the OpenCV windows.

## Status

This is an unfinished prototype from a series of experiments, not a finished app.
