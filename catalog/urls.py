from rest_framework.routers import DefaultRouter

from .views import BookViewSet, TagViewSet

router = DefaultRouter()
router.register("books", BookViewSet, basename="book")
router.register("tags", TagViewSet, basename="tag")

urlpatterns = router.urls
