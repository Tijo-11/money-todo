from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Project, ProjectTask
from .forms import ProjectForm, ProjectTaskForm

from django.contrib.auth.forms import UserCreationForm
def home(request):
    if request.user.is_authenticated:
        return redirect('project_list')
    quotes = [
        {"text": "If you would be wealthy, think of saving as well as getting.", "author": "Benjamin Franklin"},
        {"text": "You don't get rich off your day job, you get rich off your homework.", "author": "Daymond John"},
        {"text": "Do not save what is left after spending, but spend what is left after saving.", "author": "Warren Buffett"},
        {"text": "Riches do not respond to wishes. They respond to definite plans, backed by definite desires, through constant persistence.", "author": "Napoleon Hill (from Think and Grow Rich)"},
        {"text": "The only point in making money is, you can tell some big shot where to go.", "author": "Humphrey Bogart"},
    ]
    return render(request, 'todo/home.html', {'quotes': quotes})




def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully. Please log in.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'todo/register.html', {'form': form})




@login_required
def project_list(request):
    projects = Project.objects.filter(user=request.user)
    return render(request, 'todo/project_list.html', {'projects': projects})

@login_required
def project_create(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.user = request.user
            project.save()
            messages.success(request, 'Project created successfully.')
            return redirect('project_list')
    else:
        form = ProjectForm()
    return render(request, 'todo/project_form.html', {'form': form, 'title': 'Create Project'})

@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)
    tasks = project.tasks.filter(completed=False)
    completed_tasks = project.tasks.filter(completed=True)
    return render(request, 'todo/project_detail.html', {
        'project': project,
        'tasks': tasks,
        'completed_tasks': completed_tasks
    })

@login_required
def project_update(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated successfully.')
            return redirect('project_detail', pk=pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, 'todo/project_form.html', {'form': form, 'title': 'Update Project'})

@login_required
def project_delete(request, pk):
    project = get_object_or_404(Project, pk=pk, user=request.user)
    if request.method == 'POST':
        project.delete()
        messages.success(request, 'Project deleted successfully.')
        return redirect('project_list')
    return render(request, 'todo/project_confirm_delete.html', {'project': project})

@login_required
def task_create(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk, user=request.user)
    if request.method == 'POST':
        form = ProjectTaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.project = project
            task.save()
            messages.success(request, 'Task created successfully.')
            return redirect('project_detail', pk=project_pk)
    else:
        form = ProjectTaskForm()
    return render(request, 'todo/task_form.html', {'form': form, 'project': project, 'title': 'Create Task'})

@login_required
def task_update(request, project_pk, pk):
    project = get_object_or_404(Project, pk=project_pk, user=request.user)
    task = get_object_or_404(ProjectTask, pk=pk, project=project, user=request.user)
    if request.method == 'POST':
        form = ProjectTaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated successfully.')
            return redirect('project_detail', pk=project_pk)
    else:
        form = ProjectTaskForm(instance=task)
    return render(request, 'todo/task_form.html', {'form': form, 'project': project, 'title': 'Update Task'})

@login_required
def task_delete(request, project_pk, pk):
    project = get_object_or_404(Project, pk=project_pk, user=request.user)
    task = get_object_or_404(ProjectTask, pk=pk, project=project, user=request.user)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted successfully.')
        return redirect('project_detail', pk=project_pk)
    return render(request, 'todo/task_confirm_delete.html', {'task': task, 'project': project})