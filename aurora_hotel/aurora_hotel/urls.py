from django.contrib import admin
from django.urls import path, include
from main import views  # ← Add this import

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls')),  # ← Keep this LAST
]