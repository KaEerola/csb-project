from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login
from django.utils import timezone

from .forms import ChoiceFormSet, QuestionForm
from .models import Question, Choice


def index(request):
    search_query = request.GET.get('q', '').strip()
    questions = Question.objects.select_related('owner').order_by('-pub_date')
    if search_query:
        # OWASP A03 fix would be to use the ORM's filter method instead of raw SQL to prevent SQL injection
        sql = "SELECT * FROM polls_question WHERE question_text LIKE '%%"+search_query+"%%' ORDER BY pub_date DESC"
        questions = Question.objects.raw(sql)
        # questions = questions.filter(question_text__icontains=search_query)
    else:
        questions = questions[:5]
    context = {
        'latest_question_list': questions,
        'search_query': search_query,
    }
    return render(request, 'polls/index.html', context)


def detail(request, question_id):
    question = get_object_or_404(
        Question.objects.select_related('owner'),
        pk=question_id,
    )
    return render(request, 'polls/detail.html', {'question': question})


def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    try:
        selected_choice = question.choice_set.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        # Redisplay the question voting form.
        return render(request, 'polls/detail.html', {
            'question': question,
            'error_message': "You didn't select a choice.",
        })
    else:
        selected_choice.votes += 1
        selected_choice.save()
        # Always return an HttpResponseRedirect after successfully dealing
        # with POST data. This prevents data from being posted twice if a
        # user hits the Back button.
        return HttpResponseRedirect(reverse('polls:results', args=(question.id,)))


def results(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    return render(request, 'polls/results.html', {'question': question})


@login_required(login_url='polls:login')
def create_question(request):
    return question_form(request)


@login_required(login_url='polls:login')
def edit_question(request, question_id):
    # OWASP A01 fix would be to add owner=request.user into the get_object_or_404 call to ensure that only the owner can edit their question
    question = get_object_or_404(Question, pk=question_id)
    # question = get_object_or_404(Question, pk=question_id, owner=request.user)
    return question_form(request, question)


def question_form(request, question=None):
    is_new = question is None
    form = QuestionForm(request.POST or None, instance=question)
    choice_formset = ChoiceFormSet(request.POST or None, instance=question)

    if request.method == 'POST':
        form_is_valid = form.is_valid()
        formset_is_valid = choice_formset.is_valid()
        if form_is_valid and formset_is_valid:
            with transaction.atomic():
                question = form.save(commit=False)
                if is_new:
                    question.owner = request.user
                    question.pub_date = timezone.now()
                question.save()
                choice_formset.instance = question
                choice_formset.save()
            return redirect('polls:detail', question_id=question.pk)

    return render(request, 'polls/question_form.html', {
        'form': form,
        'choice_formset': choice_formset,
        'is_new': is_new,
    })


@login_required(login_url='polls:login')
def delete_question(request, question_id):
    # OWASP A01 fix would be to add owner=request.user into the get_object_or_404 call to ensure that only the owner can delete their question
    question = get_object_or_404(Question, pk=question_id)
    # question = get_object_or_404(Question, pk=question_id, owner=request.user)
    if request.method == 'POST':
        question.delete()
        return redirect('polls:index')
    return render(request, 'polls/question_confirm_delete.html', {
        'question': question,
    })


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return HttpResponseRedirect(reverse('polls:index'))
    else:
        form = UserCreationForm()
    return render(request, 'polls/register.html', {'form': form})

# OWASP A09 fix would be to log failed login attempts so that the admin can see them, for brute force attacks.
# from logging import getLogger
# logger = getLogger(__name__)
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return HttpResponseRedirect(reverse('polls:index'))
        # else:
            # logger.warning(f"Failed login attempt for username: {request.POST.get('username')}")
    else:
        form = AuthenticationForm()
    return render(request, 'polls/login.html', {'form': form})
