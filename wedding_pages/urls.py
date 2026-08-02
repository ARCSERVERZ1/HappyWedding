"""
URL configuration for HappyWedding project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.contrib import admin
from django.urls import path , include
from .views import *
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('',custom_login_view, name='login'),
    path('logout/', custom_logout_view, name='logout'),
    path('render/<uuid:wid>/', render_page),
    path('profiles/', ProfileManageView.as_view(), name='manage-profiles'),
    path('profile/<uuid:wid>/page/', manage_wedding_page, name='manage_wedding_page'),
    path('profile/<uuid:wid>/events/', manage_wedding_events, name='manage_wedding_events'),
    path('profile/<uuid:wid>/contacts/', manage_contacts, name='manage_contacts'),
    path('profile/<uuid:wid>/carousel/', manage_carousel, name='manage_carousel'),
    path('profile/<uuid:wid>/features/', manage_features, name='manage_features'),
    path('json-resp/<uuid:wid>/', get_wedding_details_view, name='get_wedding_details_view'),
path('profile/<uuid:wid>/memory-wall/', manage_memory_wall, name='manage_memory_wall'),


]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)