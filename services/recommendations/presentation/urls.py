from django.urls import path

from . import views

urlpatterns = [
    path("recommendation-pools/", views.RecommendationPoolListView.as_view()),
    path("recommendation-pools/<uuid:pool_id>/", views.RecommendationPoolDetailView.as_view()),
    path("recommendation-pools/<uuid:pool_id>/recommendations/", views.PrepareRecommendationsView.as_view()),
    path("recommendation-pools/<uuid:pool_id>/likes/", views.LikesView.as_view()),
    path("recommendation-pools/<uuid:pool_id>/rejections/", views.RejectionsView.as_view()),
    path("recommendation-pools/<uuid:pool_id>/undo/", views.UndoView.as_view()),
]
