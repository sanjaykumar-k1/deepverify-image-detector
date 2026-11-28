from django.db import models
from django.contrib.auth.models import User


class Scan(models.Model):
    MEDIA_TYPES = [
        ('image', 'Image'),
        ('video', 'Video'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    media = models.FileField(upload_to='scans/')
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPES, default='image')
    frames_analyzed = models.PositiveIntegerField(default=0)
    ai_probability = models.FloatField(null=True, blank=True)
    verdict = models.CharField(max_length=30, blank=True)
    content_summary = models.TextField(blank=True)
    people_count = models.PositiveIntegerField(default=0)
    content_data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.media_type} - {self.verdict}"
