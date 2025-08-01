import os

project_name = 'student_project'
app_name = 'student_app'

def create_project_structure():
    if not os.path.exists(project_name):
        os.makedirs(project_name)
    os.chdir(project_name)
    os.system(f'django-admin startproject {project_name} .')
    os.system(f'django-admin startapp {app_name}')

    with open('requirements.txt', 'w') as f:
        f.write('Django\ngunicorn')

    os.makedirs(os.path.join(app_name, 'templates', app_name), exist_ok=True)
    os.makedirs(os.path.join(app_name, 'static', 'css'), exist_ok=True)

    with open(os.path.join(app_name, 'models.py'), 'w') as f:
        f.write(
            f'''from django.db import models

class Student(models.Model):
    name = models.CharField(max_length=100)
    roll_no = models.CharField(max_length=20)
    grade = models.CharField(max_length=10)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f'{{self.name}} ({{self.roll_no}})'
'''
        )

    with open(os.path.join(app_name, 'forms.py'), 'w') as f:
        f.write(
            f'''from django import forms
from .models import Student

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name', 'roll_no', 'grade', 'is_active']

    def clean_roll_no(self):
        roll_no = self.cleaned_data.get('roll_no')
        if not roll_no.isdigit():
            raise forms.ValidationError('Roll number must be numeric.')
        return roll_no
'''
        )

    with open(os.path.join(app_name, 'views.py'), 'w') as f:
        f.write(
            f'''from django.shortcuts import render, get_object_or_404, redirect
from .models import Student
from .forms import StudentForm

def student_list(request):
    students = Student.objects.all()
    return render(request, '{app_name}/student_list.html', {{{{ 'students': students }}}})

def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    return render(request, '{app_name}/student_detail.html', {{{{ 'student': student }}}})

def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('student_list')
    else:
        form = StudentForm()
    return render(request, '{app_name}/student_form.html', {{{{ 'form': form }}}})

def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)
    return render(request, '{app_name}/student_form.html', {{{{ 'form': form }}}})

def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        student.delete()
        return redirect('student_list')
    return render(request, '{app_name}/student_confirm_delete.html', {{{{ 'student': student }}}})
'''
        )

    with open(os.path.join(app_name, 'urls.py'), 'w') as f:
        f.write(
            f'''from django.urls import path
from . import views

urlpatterns = [
    path('', views.student_list, name='student_list'),
    path('add/', views.student_create, name='student_create'),
    path('<int:pk>/', views.student_detail, name='student_detail'),
    path('<int:pk>/edit/', views.student_update, name='student_update'),
    path('<int:pk>/delete/', views.student_delete, name='student_delete'),
]
'''
        )

    with open(os.path.join(app_name, 'admin.py'), 'w') as f:
        f.write(
            f'''from django.contrib import admin
from .models import Student

admin.site.register(Student)
'''
        )

    with open(os.path.join(project_name, 'urls.py'), 'w') as f:
        f.write(
            f'''from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('{app_name}.urls')),
]
'''
        )

    with open(os.path.join(project_name, 'settings.py'), 'r') as f:
        settings_content = f.read()

    settings_content = settings_content.replace(
        '\'django.middleware.common.CommonMiddleware\',',
        '\'django.middleware.common.CommonMiddleware\',\n    \'django.middleware.csrf.CsrfViewMiddleware\','
    )

    settings_content = settings_content.replace(
        '\'django.contrib.staticfiles\'',
        f'\'{app_name}\',\n    \'django.contrib.staticfiles\''
    )

    with open(os.path.join(project_name, 'settings.py'), 'w') as f:
        f.write(settings_content)

    with open(os.path.join(app_name, 'templates', app_name, 'base.html'), 'w') as f:
        f.write(
            f'''<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Student Record Manager</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="/">Student Records</a>
            <div class="collapse navbar-collapse">
                <ul class="navbar-nav me-auto mb-2 mb-lg-0">
                    <li class="nav-item">
                        <a class="nav-link" href="/">Students</a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="/add/">Add New</a>
                    </li>
                </ul>
            </div>
        </div>
    </nav>
    <div class="container mt-4">
        {{{{% block content %}}}}{{{{ %}}}}
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
'''
        )

    with open(os.path.join(app_name, 'templates', app_name, 'student_list.html'), 'w') as f:
        f.write(
            f'''{{{{% extends '{app_name}/base.html' %}}}}
{{{{% block content %}}}}
    <h1 class="mb-4">Student List</h1>
    <a href="{{{{% url 'student_create' %}}}}" class="btn btn-primary mb-3">Add New Student</a>
    <div class="table-responsive">
        <table class="table table-striped table-hover">
            <thead>
                <tr>
                    <th>Roll No</th>
                    <th>Name</th>
                    <th>Grade</th>
                    <th>Status</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                {{{{% for student in students %}}}}
                <tr>
                    <td>{{{{ student.roll_no }}}}</td>
                    <td>{{{{ student.name }}}}</td>
                    <td>{{{{ student.grade }}}}</td>
                    <td>{{{{% if student.is_active %}}}}Active{{{{% else %}}}}Inactive{{{{% endif %}}}}</td>
                    <td>
                        <a href="{{{{% url 'student_detail' student.pk %}}}}" class="btn btn-sm btn-info text-white">View</a>
                        <a href="{{{{% url 'student_update' student.pk %}}}}" class="btn btn-sm btn-warning">Edit</a>
                        <a href="{{{{% url 'student_delete' student.pk %}}}}" class="btn btn-sm btn-danger">Delete</a>
                    </td>
                </tr>
                {{{{% endfor %}}}}
            </tbody>
        </table>
    </div>
{{{{% endblock %}}}}
'''
        )

    with open(os.path.join(app_name, 'templates', app_name, 'student_detail.html'), 'w') as f:
        f.write(
            f'''{{{{% extends '{app_name}/base.html' %}}}}
{{{{% block content %}}}}
    <h1 class="mb-4">Student Details</h1>
    <div class="card">
        <div class="card-body">
            <h5 class="card-title">{{{{ student.name }}}}</h5>
            <p class="card-text"><strong>Roll No:</strong> {{{{ student.roll_no }}}}</p>
            <p class="card-text"><strong>Grade:</strong> {{{{ student.grade }}}}</p>
            <p class="card-text"><strong>Status:</strong> {{{{ %}} if student.is_active %}}}}Active{{{{% else %}}}}Inactive{{{{% endif %}}}}</p>
            <a href="{{{{% url 'student_list' %}}}}" class="btn btn-secondary mt-3">Back to List</a>
            <a href="{{{{% url 'student_update' student.pk %}}}}" class="btn btn-warning mt-3">Edit</a>
        </div>
    </div>
{{{{% endblock %}}}}
'''
        )

    with open(os.path.join(app_name, 'templates', app_name, 'student_form.html'), 'w') as f:
        f.write(
            f'''{{{{% extends '{app_name}/base.html' %}}}}
{{{{% block content %}}}}
    <h1 class="mb-4">{{{{% if form.instance.pk %}}}}Update Student{{{{% else %}}}}Add New Student{{{{% endif %}}}}</h1>
    <form method="post">
        {{{{% csrf_token %}}}}
        {{{{ form.as_p }}}}
        <button type="submit" class="btn btn-primary mt-3">{{{{% if form.instance.pk %}}}}Update{{{{% else %}}}}Add{{{{% endif %}}}}</button>
        <a href="{{{{% url 'student_list' %}}}}" class="btn btn-secondary mt-3">Cancel</a>
    </form>
{{{{% endblock %}}}}
'''
        )

    with open(os.path.join(app_name, 'templates', app_name, 'student_confirm_delete.html'), 'w') as f:
        f.write(
            f'''{{{{% extends '{app_name}/base.html' %}}}}
{{{{% block content %}}}}
    <h1 class="mb-4">Delete Student</h1>
    <div class="alert alert-danger" role="alert">
        Are you sure you want to delete the student "{{{{ student.name }}}}"?
    </div>
    <form method="post">
        {{{{% csrf_token %}}}}
        <button type="submit" class="btn btn-danger">Yes, delete</button>
        <a href="{{{{% url 'student_detail' student.pk %}}}}" class="btn btn-secondary">No, cancel</a>
    </form>
{{{{% endblock %}}}}
'''
        )

    print('\n')
    print('Project generation complete!')
    print('----------------------------------------------------')
    print('Next steps:')
    print(f'1. Navigate into the project directory: cd {project_name}')
    print('2. (Optional but recommended) Create a virtual environment: python -m venv venv')
    print('3. Activate the virtual environment (Linux/macOS): source venv/bin/activate')
    print('4. Activate the virtual environment (Windows): venv\\Scripts\\activate')
    print('5. Install the dependencies: pip install -r requirements.txt')
    print('6. Apply migrations to create the database: python manage.py makemigrations')
    print('7. Finalize database setup: python manage.py migrate')
    print('8. Create a superuser for the admin panel: python manage.py createsuperuser')
    print('9. Run the development server: python manage.py runserver')
    print('\n')
    print('You can now access your application at http://127.0.0.1:8000')
    print('You can also access the admin panel at http://127.0.0.1:8000/admin')

if __name__ == '__main__':
    create_project_structure()