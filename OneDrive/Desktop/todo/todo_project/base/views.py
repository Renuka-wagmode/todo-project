from django.shortcuts import render, redirect
from django.views.generic.edit import FormView
from django.urls import reverse_lazy

from django.contrib.auth.views import LoginView
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from .models import Task
from .forms import TaskForm

# --- AUTHENTICATION VIEWS ---

class CustomLoginView(LoginView):
    template_name = 'base/login.html'
    fields = '__all__'
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy('tasks')

class RegisterPage(FormView):
    template_name = 'base/register.html'
    form_class = UserCreationForm
    redirect_authenticated_user = True
    success_url = reverse_lazy('tasks')

    def form_valid(self, form):
        user = form.save()
        if user is not None:
            login(self.request, user)
        return super(RegisterPage, self).form_valid(form)
    
    def get_form(self,form_class=None):
        form=super().get_form(form_class)
        for feild in form.fields.values():
            feild.help_text=""
            return form


def logout_user(request):
    logout(request)
    return redirect('login')


# --- TASK MANAGEMENT VIEWS ---

@login_required(login_url='login')
def task_list(request):
    tasks = Task.objects.filter(user=request.user)
    count = tasks.filter(complete=False).count()

    search_input = request.GET.get('search-area') or ''
    if search_input:
        tasks = tasks.filter(title__icontains=search_input)

    context = {
        'tasks': tasks,
        'count': count,
        'search_input': search_input,
        'now': timezone.now()
    }
    return render(request, 'base/task_list.html', context)

@login_required(login_url='login')
def task_create(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            return redirect('tasks')
    else:
        form = TaskForm()
    return render(request, 'base/task_form.html', {'form': form})

@login_required(login_url='login')
def task_update(request, pk):
    try:
        task = Task.objects.get(id=pk)
    except Task.DoesNotExist:
        return redirect('tasks')

    if task.user != request.user:
        return redirect('tasks')

    form = TaskForm(instance=task)
    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect('tasks')
            
    return render(request, 'base/task_form.html', {'form': form})

@login_required(login_url='login')
def task_delete(request, pk):
    try:
        task = Task.objects.get(id=pk)
    except Task.DoesNotExist:
        return redirect('tasks')

    if task.user != request.user:
        return redirect('tasks')

    if request.method == 'POST':
        task.delete()
        return redirect('tasks')
        
    return render(request, 'base/task_delete.html', {'item': task})