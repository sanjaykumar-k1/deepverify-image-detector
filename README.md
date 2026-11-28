# DeepVerify.AI

A Django web app that checks whether a photo or video is AI-generated, and describes what is in it (objects, scene, how many people).

## Screenshots
| Home | Result |
|---|---|
| ![Home](screenshots/home.png) | ![Result](screenshots/result-real.png) |
| ![People](screenshots/result-people.png) | ![History](screenshots/history.png) |

## Features
- Register, log in, log out. Every user sees only their own scans
- Upload an image (JPG, PNG, WEBP) or a video (MP4, AVI, MOV, MKV) up to 50 MB
- **Real vs AI check**: three pretrained Hugging Face image classifiers vote, and the average gives an AI probability
- **Three-way verdict**: Likely Real, Likely AI-generated, or Uncertain when the detectors disagree
- **Video**: samples 6 evenly spaced frames with OpenCV and checks each one
- **Content description**: a vision model (Groq API) returns a summary, people count, objects and scene
- Scan history and Django admin

## How it works
1. The upload is saved as a `Scan` record (Django model).
2. Images go straight to the detectors. For videos, OpenCV extracts frames first.
3. Each of the three models returns an AI probability. The average decides the verdict (75% and above: AI, 45% and below: real, otherwise uncertain).
4. One image (or the middle video frame) is sent to a vision model to describe what is in it.
5. The result page shows the verdict, per-model scores, and the description.

## Tech stack
Python, Django, SQLite, Hugging Face Transformers, PyTorch (CPU), OpenCV, Pillow, Groq API, Bootstrap-free custom CSS.

## Results and limitations
I tested the detectors on **36 images I collected myself**: 17 real phone photos and 19 AI images from several generators.

| | Result |
|---|---|
| Forced real/fake accuracy, best single model | 69% |
| Forced real/fake accuracy, 3-model average | 61% |
| With the "Uncertain" option: correct / wrong / uncertain | 14 / 5 / 17 |
| Accuracy on the images where it gave a verdict | 74% (14 of 19) |

What this means:
- Free pretrained detectors are **not reliable on everyday phone photos**, especially compressed ones. The three models often disagree, so the app returns "Uncertain" instead of forcing a guess.
- The test set is small. One image is about 3% of the score, so differences between models are within noise.
- Video analysis is frame-by-frame only. It does not use motion or face-movement cues.
- The people count and descriptions come from a vision model and can be wrong.
- Treat every result as a signal, not proof.

You can reproduce the test: put your own images in `test_images/real` and `test_images/fake`, then run `python evaluate.py`.

## Run it locally (Windows)
```
git clone <this repo url>
cd deepverify
python -m venv venv
venv\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```
Create a `.env` file in the project root:
```
GROQ_API_KEY=your_key_from_console.groq.com
```
Then:
```
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000/. The first scan downloads about 1 GB of model files, so it is slow once.

## Privacy
The image (or one video frame) is sent to the Groq API for the content description. Do not upload private photos.

## Ideas for next version
- Fine-tune my own detector on a larger dataset
- Use motion and face cues for video
- Deploy with a GPU-backed worker