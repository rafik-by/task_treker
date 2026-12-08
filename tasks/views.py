from django.shortcuts import render
from django.contrib.auth import authenticate, login
from .form import LoginForm
from django.http import HttpResponse
# Create your views here.


def login_user(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)

        if form.is_valid():
            cd = form.cleaned_data
            user = authenticate(request, 
                                username = cd['username']
                                password = cd['password'])