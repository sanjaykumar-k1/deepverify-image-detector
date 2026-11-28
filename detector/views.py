from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm
from django.shortcuts import get_object_or_404
from .forms import UploadForm, IMAGE_EXT
from .models import Scan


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