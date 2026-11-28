from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm
from django.shortcuts import get_object_or_404
from .forms import UploadForm, IMAGE_EXT
from .models import Scan
from .ai_detector import analyze_image, verdict_from_probability
from .video_analyzer import analyze_video


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'detector/register.html', {'form': form})


@login_required
def home(request):
    if request.method == 'POST':
        form = UploadForm(request.POST, request.FILES)
        if form.is_valid():
            scan = form.save(commit=False)
            scan.user = request.user
            ext = scan.media.name.rsplit('.', 1)[-1].lower()
            scan.media_type = 'image' if ext in IMAGE_EXT else 'video'
            scan.save()

            try:
                if scan.media_type == 'image':
                    p, scores = analyze_image(scan.media.path)
                    scan.content_data = {'model_scores': scores}
                else:
                    p, scores, frame_probs = analyze_video(scan.media.path)
                    scan.frames_analyzed = len(frame_probs)
                    scan.content_data = {'model_scores': scores, 'frame_scores': frame_probs}
                scan.ai_probability = p
                scan.verdict = verdict_from_probability(p)
            except Exception as e:
                scan.verdict = "Analysis failed"
                scan.content_summary = str(e)
            scan.save()

            return redirect('result', pk=scan.pk)
    else:
        form = UploadForm()

    recent = Scan.objects.filter(user=request.user).order_by('-created_at')[:5]
    return render(request, 'detector/home.html', {'form': form, 'recent': recent})


@login_required
def result(request, pk):
    scan = get_object_or_404(Scan, pk=pk, user=request.user)
    return render(request, 'detector/result.html', {'scan': scan})


@login_required
def history(request):
    scans = Scan.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'detector/history.html', {'scans': scans})