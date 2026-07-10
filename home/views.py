from django.shortcuts import render, redirect, get_object_or_404
from .models import Subject
from .forms import SubjectForm

from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User


# Grade Mapping
GRADE_POINTS = {
    'S': 10,
    'A': 9,
    'B': 8,
    'C': 7,
    'D': 6,
    'F': 0
}


@login_required(login_url='/login/')
def cgpa_calculator(request):

    subjects = Subject.objects.all()
    form = SubjectForm()

    if request.method == "POST":
        form = SubjectForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect('cgpa_calculator')

    total_credits = 0
    total_grade_points = 0

    for subject in subjects:
        total_credits += subject.credit
        total_grade_points += (
            subject.credit *
            GRADE_POINTS.get(subject.grade, 0)
        )

    cgpa = 0

    if total_credits != 0:
        cgpa = total_grade_points / total_credits

    context = {
        'subjects': subjects,
        'form': form,
        'cgpa': round(cgpa, 2)
    }

    return render(request, 'index.html', context)


@login_required(login_url='/login/')
def edit_subject(request, subject_id):

    subject = get_object_or_404(
        Subject,
        id=subject_id
    )

    if request.method == "POST":

        form = SubjectForm(
            request.POST,
            instance=subject
        )

        if form.is_valid():
            form.save()
            return redirect('cgpa_calculator')

    else:
        form = SubjectForm(instance=subject)

    context = {
        'form': form,
        'subject_id': subject_id
    }

    return render(
        request,
        'edit_subject.html',
        context
    )


@login_required(login_url='/login/')
def delete_subject(request, subject_id):

    subject = get_object_or_404(
        Subject,
        id=subject_id
    )

    subject.delete()

    return redirect('cgpa_calculator')


@login_required(login_url='/login/')
def result(request):

    subjects = Subject.objects.all()

    total_credits = 0
    total_grade_points = 0

    for subject in subjects:
        total_credits += subject.credit
        total_grade_points += (
            subject.credit *
            GRADE_POINTS.get(subject.grade, 0)
        )

    cgpa = 0

    if total_credits != 0:
        cgpa = total_grade_points / total_credits

    context = {
        'subjects': subjects,
        'cgpa': round(cgpa, 2)
    }

    return render(
        request,
        'pdf.html',
        context
    )


# LOGIN
def login_page(request):

    if request.method == "POST":

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('cgpa_calculator')

        messages.error(
            request,
            "Invalid Username or Password"
        )

    return render(request, 'login.html')


# REGISTER
def register_page(request):

    if request.method == "POST":

        username = request.POST.get('username')
        password = request.POST.get('password')

        if User.objects.filter(
            username=username
        ).exists():

            messages.error(
                request,
                "Username already exists"
            )

            return redirect('register')

        user = User.objects.create_user(
            username=username,
            password=password
        )

        user.save()

        messages.success(
            request,
            "Account Created Successfully"
        )

        return redirect('login')

    return render(request, 'register.html')


# LOGOUT
def custom_logout(request):

    logout(request)

    return redirect('login')