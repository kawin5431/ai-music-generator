from django.urls import path
from .views import (
    UserListView, UserDetailView,
    SongListView, SongDetailView,
    GenerationRequestListView,
    FavoriteListView, FavoriteDetailView,
    DownloadRecordListView,
)

urlpatterns = [
    path('users/', UserListView.as_view()),
    path('users/<int:pk>/', UserDetailView.as_view()),
    path('songs/', SongListView.as_view()),
    path('songs/<int:pk>/', SongDetailView.as_view()),
    path('generation-requests/', GenerationRequestListView.as_view()),
    path('favorites/', FavoriteListView.as_view()),
    path('favorites/<int:pk>/', FavoriteDetailView.as_view()),
    path('downloads/', DownloadRecordListView.as_view()),
]
