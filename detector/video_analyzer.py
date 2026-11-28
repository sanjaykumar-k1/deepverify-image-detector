import cv2
from PIL import Image
from .ai_detector import analyze_pil


def sample_frames(path, n=6):
    """Video-la n frames evenly eduthu PIL images-ah return pannum."""
    cap = cv2.VideoCapture(path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total <= 0:
        cap.release()
        raise ValueError("Could not read video (unsupported format?)")

    frames = []
    for i in range(n):
        idx = int(total * (i + 0.5) / n)      # evenly spread positions
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, frame = cap.read()
        if ok:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  # OpenCV BGR, models RGB
            frames.append(Image.fromarray(rgb))
    cap.release()
    return frames


def analyze_video(path, n_frames=6):
    frames = sample_frames(path, n_frames)
    if not frames:
        raise ValueError("No frames could be read from the video")

    frame_probs = []
    sums = {}
    for fr in frames:
        p, scores = analyze_pil(fr)
        frame_probs.append(round(p, 3))
        for k, v in scores.items():
            sums[k] = sums.get(k, 0) + v

    model_scores = {k: round(v / len(frames), 3) for k, v in sums.items()}
    avg = sum(frame_probs) / len(frame_probs)
    return avg, model_scores, frame_probs