from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from .form import LoginForm 
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
# Create your views here.

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request,user)
            return redirect('/')
    else:
        form = UserCreationForm()

    return render(request, 'registration/register.html', {'form': form})
def login_user(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)

        if form.is_valid():
            cd = form.cleaned_data
            user = authenticate(request, username = cd['username'], password = cd['password'])

            if user is not None:
                login(request, user)
                return HttpResponse('Authentication was succesfull')

            else:
                return HttpResponse('Authentication failed, please try again')
    else:
        form = LoginForm()

    return render(request, 'login.html', {'form':form})  

@login_required
def profile(request):
    return render(request, 'profile.html') 

class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'profile.html'

    