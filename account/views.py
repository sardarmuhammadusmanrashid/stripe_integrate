from django.contrib import messages
from django.shortcuts import render,redirect
from traffic_img.models import Users
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login as auth_login
# Create your views here.
@csrf_exempt
def account(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        if Users.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists. Please use a different email.')
            return render(request, 'signup.html')
        Users.objects.create_user(email=email, password=password)
        messages.success(request, 'Account created successfully. Please log in.')
        return render(request, 'signup.html')

    return render(request, 'signup.html')
@csrf_exempt
def login(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        try:
            # user = Users.objects.get(email=email)
            user_Data = authenticate(request, email=email, password=password)
            if user_Data is not None:
                auth_login(request, user_Data)
                messages.success(request, 'Login successful.')
                return redirect('home')
            else:
                messages.error(request, 'Invalid password. Please try again.')
        except Users.DoesNotExist:
            messages.error(request, 'Email does not exist. Please sign up first.')
    return render(request, 'login.html')