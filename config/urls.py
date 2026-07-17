"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from classes import views as classes_views

urlpatterns = [
    # 0. 루트 주소 → 홈 화면 (로그인 시 다가오는 수업/잔여석 클래스, 비로그인 시 클래스 목록)
    path('', classes_views.home, name='home'),

    # 1. 관리자 대시보드 주소
    path('admin/', admin.site.urls),

    # 2. 회원 관리 및 인증 관련 주소
    path('accounts/', include('accounts.urls')),

    # 3. 클래스/스포츠 관련 주소
    path('classes/', include('classes.urls')),

    # 4. 예약/출석 관련 주소
    path('reservations/', include('reservations.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
