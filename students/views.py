from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Avg, Min, Max, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import LoginForm, PreferencesForm, RegisterForm, StudentForm, StudentSearchForm
from .models import Course, Student


# ─────────────────────────────────────────────
# Public views
# ─────────────────────────────────────────────

def dashboard(request):
    """Home page — aggregated statistics overview."""
    total_students = Student.objects.count()
    total_courses = Course.objects.count()

    # Aggregate: students per course
    students_by_course = (
        Course.objects.annotate(student_count=Count('students'))
        .order_by('-student_count')
    )

    # QuerySet ops: most recent 5 enrollments
    recent_students = Student.objects.select_related('course').order_by('-enrollment_date')[:5]

    # Exclude students with no course for "enrolled" count
    enrolled_count = Student.objects.exclude(course=None).count()

    context = {
        'total_students': total_students,
        'total_courses': total_courses,
        'enrolled_count': enrolled_count,
        'students_by_course': students_by_course,
        'recent_students': recent_students,
    }
    return render(request, 'students/dashboard.html', context)


def course_list(request):
    """List all courses with annotated student counts."""
    courses = Course.objects.annotate(
        student_count=Count('students')
    ).order_by('title')
    return render(request, 'students/course_list.html', {'courses': courses})


def health_check(request):
    """Simple health-check endpoint — returns HTTP 200."""
    return HttpResponse('OK', content_type='text/plain', status=200)


# ─────────────────────────────────────────────
# Student CRUD (login required)
# ─────────────────────────────────────────────

@login_required
def student_list(request):
    """
    Lists students with search, filter, sort, and pagination.
    Demonstrates: filter, exclude, order_by, Q objects, Paginator.
    """
    form = StudentSearchForm(request.GET or None)
    qs = Student.objects.select_related('course').all()

    search = request.GET.get('search', '').strip()
    course_id = request.GET.get('course', '')
    sort = request.GET.get('sort', 'name')

    if search:
        qs = qs.filter(Q(name__icontains=search) | Q(email__icontains=search))

    if course_id:
        qs = qs.filter(course__id=course_id)

    valid_sorts = {'name', '-name', 'enrollment_date', '-enrollment_date'}
    if sort in valid_sorts:
        qs = qs.order_by(sort)

    # Example of exclude: students enrolled before 2020
    old_students_excluded = qs.exclude(enrollment_date__year__lt=2020)

    items_per_page = request.session.get('items_per_page', 10)
    paginator = Paginator(qs, items_per_page)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    context = {
        'page_obj': page_obj,
        'form': form,
        'search': search,
        'course_id': course_id,
        'sort': sort,
        'total_count': qs.count(),
        'filtered': bool(search or course_id),
    }
    return render(request, 'students/student_list.html', context)


@login_required
def student_detail(request, pk):
    """Detail page for a single student — 404 if not found."""
    student = get_object_or_404(Student, pk=pk)
    return render(request, 'students/student_detail.html', {'student': student})


@login_required
def student_create(request):
    """Create a new student (GET shows form, POST validates and saves)."""
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Student "{student.name}" added successfully.')
            return redirect('students:student_detail', pk=student.pk)
        # Invalid form falls through — re-renders with errors
    else:
        form = StudentForm()

    return render(request, 'students/student_form.html', {
        'form': form,
        'page_title': 'Add Student',
        'submit_label': 'Add Student',
    })


@login_required
def student_update(request, pk):
    """Update an existing student."""
    student = get_object_or_404(Student, pk=pk)

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Student "{student.name}" updated.')
            return redirect('students:student_detail', pk=student.pk)
    else:
        form = StudentForm(instance=student)

    return render(request, 'students/student_form.html', {
        'form': form,
        'student': student,
        'page_title': f'Edit — {student.name}',
        'submit_label': 'Save Changes',
    })


@login_required
def student_delete(request, pk):
    """Confirm then delete a student."""
    student = get_object_or_404(Student, pk=pk)

    if request.method == 'POST':
        name = student.name
        student.delete()
        messages.success(request, f'Student "{name}" deleted.')
        return redirect('students:student_list')

    return render(request, 'students/student_confirm_delete.html', {'student': student})


# ─────────────────────────────────────────────
# Authentication
# ─────────────────────────────────────────────

def login_view(request):
    """
    Login with "Remember me" cookie/session handling.
    - remember_me=False  → session expires when browser closes (session cookie)
    - remember_me=True   → session lasts SESSION_COOKIE_AGE (2 weeks)
    """
    if request.user.is_authenticated:
        return redirect('students:dashboard')

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            remember_me = form.cleaned_data.get('remember_me', False)
            if remember_me:
                request.session.set_expiry(1209600)   # 2 weeks
            else:
                request.session.set_expiry(0)          # browser-session cookie

            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next') or 'students:dashboard'
            return redirect(next_url)
    else:
        form = LoginForm(request)

    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    """POST-only logout (CSRF protected)."""
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'You have been logged out.')
    return redirect('students:login')


def register_view(request):
    """User registration — creates a Django auth User."""
    if request.user.is_authenticated:
        return redirect('students:dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Account created! Welcome, {user.username}.')
            return redirect('students:dashboard')
    else:
        form = RegisterForm()

    return render(request, 'registration/register.html', {'form': form})


# ─────────────────────────────────────────────
# Session-based preferences
# ─────────────────────────────────────────────

@login_required
def preferences_view(request):
    """
    Stores theme and items-per-page in the session.
    The context processor (context_processors.py) makes these available site-wide.
    """
    if request.method == 'POST':
        form = PreferencesForm(request.POST)
        if form.is_valid():
            request.session['theme'] = form.cleaned_data['theme']
            request.session['items_per_page'] = int(form.cleaned_data['items_per_page'])
            messages.success(request, 'Preferences saved.')
            return redirect('students:preferences')
    else:
        initial = {
            'theme': request.session.get('theme', 'light'),
            'items_per_page': str(request.session.get('items_per_page', 10)),
        }
        form = PreferencesForm(initial=initial)

    return render(request, 'registration/preferences.html', {'form': form})


# ─────────────────────────────────────────────
# QuerySet showcase (bonus view)
# ─────────────────────────────────────────────

@login_required
def queryset_showcase(request):
    """
    Demonstrates various ORM QuerySet operations:
    filter, exclude, order_by, aggregate (Count, Avg, Min, Max), Q objects.
    """
    from django.db.models import Count, Avg, Min, Max

    stats = Student.objects.aggregate(
        total=Count('id'),
        earliest=Min('enrollment_date'),
        latest=Max('enrollment_date'),
    )

    by_course = (
        Course.objects.annotate(count=Count('students'))
        .filter(count__gt=0)
        .order_by('-count')
    )

    recent = Student.objects.order_by('-enrollment_date')[:3]
    no_course = Student.objects.filter(course=None)
    has_course = Student.objects.exclude(course=None)

    context = {
        'stats': stats,
        'by_course': by_course,
        'recent': recent,
        'no_course': no_course,
        'has_course': has_course,
    }
    return render(request, 'students/queryset_showcase.html', context)
