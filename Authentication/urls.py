
from django.urls import path, include
from .views import login_user


urlpatterns = [
    path('', login_user ),
    path('account/', include('django.contrib.auth.urls'))
]