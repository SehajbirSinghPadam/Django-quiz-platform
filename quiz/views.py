from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Subject, Chapter, Question, Choice, Result
import random


# ✅ Only logged-in students can access this page
@login_required(login_url='login')
def quiz_home(request):
    subjects = Subject.objects.all()
    selected_subject = None
    chapters = None
    theme_class = ""

    # When user selects subject (GET)
    if 'subject' in request.GET:
        selected_subject = Subject.objects.get(id=request.GET['subject'])
        chapters = Chapter.objects.filter(subject=selected_subject)

        # theme color logic
        name = selected_subject.name.lower()
        if "math" in name:
            theme_class = "maths-theme"
        elif "science" in name:
            theme_class = "science-theme"
        elif "sst" in name or "social" in name:
            theme_class = "sst-theme"
        elif "english" in name:
            theme_class = "english-theme"

    # When user submits subject + chapter (POST)
    if request.method == 'POST':
        subject_id = request.POST.get('subject')
        chapter_id = request.POST.get('chapter')
        questions = list(Question.objects.filter(chapter_id=chapter_id).values_list('id', flat=True))

        if not questions:
            return render(request, 'quiz_home.html', {
                'subjects': subjects,
                'error': 'No questions available for this chapter!',
                'selected_subject': selected_subject,
                'chapters': chapters
            })

        random.shuffle(questions)
        request.session['q_order'] = questions
        request.session['q_index'] = 0
        request.session['score'] = 0
        request.session['subject_id'] = subject_id
        request.session['chapter_id'] = chapter_id

        return redirect('quiz_question')

    return render(request, 'quiz_home.html', {
        'subjects': subjects,
        'selected_subject': selected_subject,
        'chapters': chapters,
        'theme_class': theme_class
    })


# ✅ Only logged-in students can answer questions
@login_required(login_url='login')
def quiz_question(request):
    q_order = request.session.get('q_order', [])
    q_index = request.session.get('q_index', 0)

    # quiz finished?
    if q_index >= len(q_order):
        return redirect('quiz_result')

    question = Question.objects.get(id=q_order[q_index])
    choices = question.choices.all()

    if request.method == 'POST':
        choice_id = request.POST.get('choice')
        selected_choice = Choice.objects.get(id=choice_id)
        if selected_choice.is_correct:
            request.session['score'] += 1
        request.session['q_index'] += 1
        return redirect('quiz_question')

    return render(request, 'quiz_question.html', {
        'question': question,
        'choices': choices,
        'q_index': q_index + 1,
        'q_total': len(q_order)
    })


# ✅ Only logged-in students can view results
@login_required(login_url='login')
def quiz_result(request):
    score = request.session.get('score', 0)
    total = len(request.session.get('q_order', []))
    subject_id = request.session.get('subject_id')
    chapter_id = request.session.get('chapter_id')

    subject = Subject.objects.get(id=subject_id)
    chapter = Chapter.objects.get(id=chapter_id)

    # save result only if logged in
    Result.objects.create(
        user=request.user,
        subject=subject,
        chapter=chapter,
        score=score,
        total=total
    )

    return render(request, 'quiz_result.html', {
        'score': score,
        'total': total,
        'subject': subject,
        'chapter': chapter
    })


# ✅ Signup page for new students
def signup(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken!")
        else:
            User.objects.create_user(username=username, password=password)
            messages.success(request, "Account created successfully! Please log in.")
            return redirect('login')

    return render(request, 'signup.html')
