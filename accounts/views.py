from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import update_session_auth_hash
from django.db.models import Avg
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import date
from django.apps import apps
from django.db.models import Count, Q
from .forms import ProfileForm
from .models import CustomUser, Course, Assignment, Grade, Announcement, Submission, Timetable, CourseMaterial, Attendance




# ── HOME ──────────────────────────────────────────────
def home(request):
    return render(request, "accounts/home.html")


# ── REGISTER ──────────────────────────────────────────
def register(request):
    if request.method == 'POST':
        admission_number = request.POST.get('admission_number', '').strip()
        first_name       = request.POST.get('first_name', '').strip()
        last_name        = request.POST.get('last_name', '').strip()
        email            = request.POST.get('email', '').strip()
        phone            = request.POST.get('phone', '').strip()
        faculty          = request.POST.get('faculty', '').strip()
        programme        = request.POST.get('programme', '').strip()
        year_of_study    = request.POST.get('year', '').strip()
        semester         = request.POST.get('semester', '').strip()
        password         = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, "accounts/register.html")

        if len(password) < 8:
            messages.error(request, "Password must be at least 8 characters.")
            return render(request, "accounts/register.html")

        if CustomUser.objects.filter(admission_number=admission_number).exists():
            messages.error(request, "An account with that admission number already exists.")
            return render(request, "accounts/register.html")

        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "An account with that email already exists.")
            return render(request, "accounts/register.html")

        student = CustomUser.objects.create_user(
            username         = admission_number,
            email            = email,
            password         = password,
            first_name       = first_name,
            last_name        = last_name,
            phone            = phone,
            admission_number = admission_number,
            faculty          = faculty,
            programme        = programme,
            year_of_study    = year_of_study,
            semester         = semester,
            role             = 'student',
        )

        messages.success(request, f"Account created! Welcome {first_name}, please log in.")
        return redirect('login')

    return render(request, "accounts/register.html")


# ── LOGIN ─────────────────────────────────────────────
def login(request):
    if request.method == 'POST':
        admission_number = request.POST.get('admission_number', '').strip()
        password         = request.POST.get('password', '')

        user = authenticate(request, username=admission_number, password=password)

        if user is not None:
            auth_login(request, user)

            if user.role == 'student':
                return redirect('dashboard')
            elif user.role == 'lecturer':
                return redirect('lecturer_dashboard')
            elif user.role == 'admin':
                return redirect('admin_dashboard')
            else:
                messages.error(request, "Your account role is not configured.")
                auth_logout(request)
                return redirect('login')
        else:
            messages.error(request, "Invalid admission number or password.")
            return render(request, "accounts/login.html")

    return render(request, "accounts/login.html")

# ── FORGOT PASSWORD ───────────────────────────────────
def forgot_password(request):
    if request.method == 'POST':
        username         = request.POST.get('username', '').strip()
        email            = request.POST.get('email', '').strip()
        new_password     = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if new_password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, 'accounts/forgot_password.html')

        if len(new_password) < 8:
            messages.error(request, "Password must be at least 8 characters.")
            return render(request, 'accounts/forgot_password.html')

        try:
            user = CustomUser.objects.get(
                username=username,
                email__iexact=email
            )
        except CustomUser.DoesNotExist:
            messages.error(request, "No account matches those details.")
            return render(request, 'accounts/forgot_password.html')

        user.set_password(new_password)
        user.save()

        messages.success(request, "Password reset successfully. Please log in.")
        return redirect('login')

    return render(request, 'accounts/forgot_password.html')

# ── STUDENT DASHBOARD ────────────────────────────────
@login_required(login_url='/login/')
def dashboard(request):

    if request.user.role != 'student':
        messages.error(request, "You are not authorized to access the student dashboard.")
        return redirect('home')

    student = request.user

    def get_all(model_name):
        for m in apps.get_models():
            if m.__name__.lower() == model_name.lower():
                try:
                    return m.objects.all()
                except:
                    return []
        return []

    def get_filtered(model_name, student):
        for m in apps.get_models():
            if m.__name__.lower() == model_name.lower():
                try:
                    if any(f.name == 'student' for f in m._meta.get_fields() if hasattr(f, 'name')):
                        return m.objects.filter(student=student)
                    return m.objects.all()
                except:
                    return m.objects.all()
        return []

    courses = get_all('Course')
    pending_assignments = get_all('Assignment')
    submitted_assignments = get_filtered('Submission', student)
    grades = get_filtered('Grade', student)
    announcements = get_all('Announcement')
    timetable = get_all('Timetable')
    resources = get_all('CourseMaterial')

    print(f"DEBUG: Found {len(courses)} courses, {len(resources)} resources")

    average_grade = round(sum(g.total for g in grades) / grades.count(), 1) if grades.exists() else 0

    return render(request, 'accounts/dashboard.html', {
        'student': student,
        'courses': courses,
        'pending_assignments': pending_assignments,
        'submitted_assignments': submitted_assignments,
        'grades': grades,
        'announcements': announcements,
        'timetable': timetable,
        'resources': resources,
        'average_grade': average_grade,
    })
# ── LECTURER DASHBOARD ────────────────────────────────
@login_required(login_url='/login/')
def lecturer_dashboard(request):
    if request.user.role != 'lecturer':
        messages.error(
            request,
            'You are not authorized to access the lecturer dashboard.'
        )

        if request.user.role == 'admin':
            return redirect('admin_dashboard')

        return redirect('dashboard')

    lecturer = request.user

    my_courses = Course.objects.filter(
        lecturer=lecturer,
        is_active=True
    )

    my_assignments = Assignment.objects.filter(
        course__in=my_courses
    ).select_related('course').order_by('-created_at')

    all_submissions = Submission.objects.filter(
        assignment__in=my_assignments
    ).select_related(
        'student', 'assignment', 'assignment__course'
    ).order_by('-submitted_at')

    pending_submissions = Submission.objects.filter(
        assignment__in=my_assignments,
        status='submitted'
    ).select_related(
        'student', 'assignment', 'assignment__course'
    ).order_by('-submitted_at')

    announcements = Announcement.objects.filter(
        posted_by=lecturer,
        is_active=True
    ).select_related('course').order_by('-posted_at')[:10]

    students = CustomUser.objects.filter(
        role='student',
        courses_enrolled__in=my_courses
    ).distinct().order_by('first_name', 'last_name')

    student_rows = []
    for student in students:
        student_courses       = my_courses.filter(students=student)
        student_assignments   = Assignment.objects.filter(
            course__in=student_courses, is_active=True
        )
        completed_assignments = Submission.objects.filter(
            student=student,
            assignment__in=student_assignments
        ).count()
        student_grades  = Grade.objects.filter(
            student=student, course__in=student_courses
        )
        average_grade = student_grades.aggregate(
            average=Avg('total')
        )['average']

        student_rows.append({
            'student'               : student,
            'courses'               : student_courses,
            'total_assignments'     : student_assignments.count(),
            'completed_assignments' : completed_assignments,
            'average_grade'         : average_grade,
        })

    context = {
        'lecturer'           : lecturer,
        'my_courses'         : my_courses,
        'my_assignments'     : my_assignments,
        'all_submissions'    : all_submissions,
        'pending_submissions': pending_submissions,
        'announcements'      : announcements,
        'student_rows'       : student_rows,
        'course_count'       : my_courses.count(),
        'assignment_count'   : my_assignments.filter(is_active=True).count(),
        'submission_count'   : pending_submissions.count(),
        'total_students'     : students.count(),
    }

    return render(request, 'accounts/lecturer_dashboard.html', context)

# ── ADD COURSE ────────────────────────────────────────

@login_required(login_url='/login/')
def add_course(request):
    if request.user.role not in ['admin', 'lecturer']:
        messages.error(request, 'You are not authorized to create courses.')
        return redirect('dashboard')

    lecturers = CustomUser.objects.filter(role='lecturer')

    if request.method == 'POST':
        if request.user.role == 'lecturer':
            lecturer_id = request.user.id
        else:
            lecturer_id = request.POST.get('lecturer') or None

        Course.objects.create(
            course_code=request.POST.get('course_code'),
            course_name=request.POST.get('course_name'),
            description=request.POST.get('description'),
            faculty=request.POST.get('faculty'),
            year=request.POST.get('year'),
            semester=request.POST.get('semester'),
            lecturer_id=lecturer_id,
            is_active=request.POST.get('is_active') == 'on'
        )

        if request.user.role == 'lecturer':
            return redirect('lecturer_dashboard')

        return redirect('admin_dashboard')

    return render(
        request,
        'accounts/add_course.html',
        {'lecturers': lecturers}
    )



@login_required(login_url='/login/')
def edit_course(request, id):
    if request.user.role != 'admin':
        messages.error(request, "You are not authorized to edit courses.")
        return redirect('dashboard')

    course = get_object_or_404(Course, id=id)
    lecturers = CustomUser.objects.filter(role='lecturer')

    if request.method == 'POST':
        course.course_code = request.POST.get('course_code')
        course.course_name = request.POST.get('course_name')
        course.description = request.POST.get('description')
        course.faculty = request.POST.get('faculty')
        course.year = request.POST.get('year')
        course.semester = request.POST.get('semester')
        course.lecturer_id = request.POST.get('lecturer') or None
        course.is_active = request.POST.get('is_active') == 'on'
        course.save()
        messages.success(request, "Course updated successfully.")
        return redirect('admin_dashboard')

    return render(
        request,
        'accounts/add_course.html',
        {'course': course, 'lecturers': lecturers}
    )


@login_required(login_url='/login/')
def delete_course(request, id):
    if request.user.role != 'admin':
        messages.error(request, "You are not authorized to delete courses.")
        return redirect('dashboard')

    if request.method != 'POST':
        messages.error(request, "Invalid request. No course was deleted.")
        return redirect('admin_dashboard')

    course = get_object_or_404(Course, id=id)
    course.delete()
    messages.success(request, "Course deleted successfully.")
    return redirect('admin_dashboard')

def export_courses(request):
    import openpyxl
    from django.http import HttpResponse
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Code", "Name", "Faculty", "Year", "Semester", "Lecturer", "Students", "Status"])
    for c in Course.objects.all():
        ws.append([
            c.course_code, c.course_name, c.get_faculty_display(), 
            f"Year {c.year}", f"Sem {c.semester}",
            f"{c.lecturer.first_name} {c.lecturer.last_name}" if c.lecturer else "Unassigned",
            c.total_students(), "Active" if c.is_active else "Inactive"
        ])
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=courses.xlsx'
    wb.save(response)
    return response

# ── POST ANNOUNCEMENT ─────────────────────────────────
@login_required(login_url='/login/')
def post_announcement(request):
    if request.user.role != 'lecturer':
        messages.error(request, "You are not authorized to post announcements.")
        return redirect('dashboard')

    lecturer       = request.user
    courses        = Course.objects.filter(lecturer=lecturer, is_active=True)
    target_choices = Announcement._meta.get_field('target').choices

    if request.method == 'POST':
        title     = request.POST.get('title', '').strip()
        body      = request.POST.get('body', '').strip()
        target    = request.POST.get('target', '').strip()
        course_id = request.POST.get('course', '').strip()

        if not title or not body or not target:
            messages.error(request, "Please fill in all required fields.")
            return render(request, 'accounts/post_announcement.html',
                         {'lecturer': lecturer, 'courses': courses,
                          'target_choices': target_choices})

        course = None
        if course_id:
            course = get_object_or_404(Course, id=course_id, lecturer=lecturer)

        Announcement.objects.create(
            title     = title,
            body      = body,
            target    = target,
            course    = course,
            posted_by = lecturer,
            is_active = True,
        )

        messages.success(request, "Announcement posted successfully.")
        return redirect('lecturer_dashboard')

    return render(request, 'accounts/post_announcement.html',
                 {'lecturer': lecturer, 'courses': courses,
                  'target_choices': target_choices})

# ── CREATE ASSIGNMENT ─────────────────────────────────
@login_required(login_url='/login/')
def create_assignment(request):
    if request.user.role != 'lecturer':
        messages.error(request, "You are not authorized to create assignments.")
        return redirect('login')

    lecturer = request.user
    courses  = Course.objects.filter(lecturer=lecturer, is_active=True)

    if request.method == 'POST':
        title       = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        course_id   = request.POST.get('course')
        due_date    = request.POST.get('due_date')
        max_marks   = request.POST.get('max_marks', 100)

        if not all([title, description, course_id, due_date]):
            messages.error(request, "All fields are required.")
            return render(request, 'accounts/create_assignment.html', {
                'courses'            : courses,
                'lecturer'           : lecturer,
                'selected_course_id' : course_id,
            })

        course = get_object_or_404(Course, id=course_id, lecturer=lecturer)

        Assignment.objects.create(
            title       = title,
            description = description,
            course      = course,
            due_date    = due_date,
            max_marks   = max_marks,
            created_by  = lecturer,
            is_active   = True,
        )

        messages.success(request, "Assignment created successfully.")
        return redirect('lecturer_dashboard')

    # Pre-select course if coming from course card button
    selected_course_id = request.GET.get('course')

    return render(request, 'accounts/create_assignment.html', {
        'courses'            : courses,
        'lecturer'           : lecturer,
        'selected_course_id' : selected_course_id,
    })

# ── VIEW ASSIGNMENT ───────────────────────────────────
@login_required(login_url='/login/')
def view_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)

    submissions = Submission.objects.filter(
        assignment=assignment
    ).select_related('student')

    enrolled_students = assignment.course.students.all().distinct()

    submitted_student_ids = submissions.values_list(
        'student_id', flat=True
    )

    not_submitted = enrolled_students.exclude(
        id__in=submitted_student_ids
    )

    context = {
        'assignment': assignment,
        'submissions': submissions,
        'not_submitted': not_submitted,
        'total_students': enrolled_students.count(),
        'submitted_count': submissions.values('student_id').distinct().count(),
        'lecturer': request.user,
    }

    return render(request, 'accounts/view_assignment.html', context)

# ── GRADE SUBMISSION ──────────────────────────────────
@login_required(login_url='/login/')
def grade_submission(request, submission_id):
    if request.user.role != 'lecturer':
        messages.error(request, "You are not authorized to grade submissions.")
        return redirect('login')

    submission = get_object_or_404(Submission, id=submission_id)

    if submission.assignment.course.lecturer != request.user:
        messages.error(request, "You are not authorized to grade this submission.")
        return redirect('lecturer_dashboard')

    if request.method == 'POST':
        marks    = request.POST.get('marks', '').strip()
        feedback = request.POST.get('feedback', '').strip()

        if not marks:
            messages.error(request, "Please enter the marks.")
            return render(request, 'accounts/grade_submission.html',
                         {'submission': submission, 'lecturer': request.user})

        try:
            marks = float(marks)
        except ValueError:
            messages.error(request, "Please enter a valid mark.")
            return render(request, 'accounts/grade_submission.html',
                         {'submission': submission, 'lecturer': request.user})

        if marks < 0 or marks > submission.assignment.max_marks:
            messages.error(request,
                f"Marks must be between 0 and {submission.assignment.max_marks}.")
            return render(request, 'accounts/grade_submission.html',
                         {'submission': submission, 'lecturer': request.user})

        submission.marks     = marks
        submission.feedback  = feedback
        submission.status    = 'graded'
        submission.graded_by = request.user
        submission.graded_at = timezone.now()
        submission.save()

        messages.success(request,
            f"Submission graded successfully for {submission.student.get_full_name()}.")
        return redirect('view_assignment', assignment_id=submission.assignment.id)

    context = {
        'submission' : submission,
        'lecturer'   : request.user,
    }
    return render(request, 'accounts/grade_submission.html', context)


# ── SUBMIT ASSIGNMENT ─────────────────────────────────
@login_required(login_url='/login/')
def submit_assignment(request, assignment_id):
    assignment = get_object_or_404(Assignment, id=assignment_id)

    # Check if already submitted
    existing_submission = Submission.objects.filter(
        assignment=assignment,
        student=request.user
    ).first()

    already_submitted = existing_submission is not None

    if request.method == 'POST':
        if already_submitted:
            messages.error(request, "You have already submitted this assignment.")
            return redirect('submit_assignment', assignment_id=assignment_id)

        file    = request.FILES.get('file')
        comment = request.POST.get('comment', '')

        if not file:
            messages.error(request, "Please attach a file.")
            return render(request, 'accounts/submit_assignment.html', {
                'assignment'          : assignment,
                'already_submitted'   : already_submitted,
                'existing_submission' : existing_submission,
            })

        Submission.objects.create(
            assignment = assignment,
            student    = request.user,
            file       = file,
            comment    = comment,
            status     = 'submitted',
        )

        messages.success(request, "Assignment submitted successfully! 🎉")
        return redirect('dashboard')

    context = {
        'assignment'          : assignment,
        'already_submitted'   : already_submitted,
        'existing_submission' : existing_submission,
    }
    return render(request, 'accounts/submit_assignment.html', context)


# ── COURSE MATERIALS ──────────────────────────────────
@login_required(login_url='/login/')
def course_materials(request, course_id):

    if request.user.role != 'lecturer':
        messages.error(request, "You are not authorized to manage course materials.")
        return redirect('dashboard')

    course = get_object_or_404(
        Course,
        id=course_id,
        lecturer=request.user
    )

    materials = CourseMaterial.objects.filter(
        course=course
    ).order_by('-uploaded_at')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        material_type = request.POST.get('material_type', '').strip()
        description = request.POST.get('description', '').strip()
        file = request.FILES.get('file')

        if not all([title, material_type, file]):
            messages.error(request, "Title, type and file are required.")
        else:
            CourseMaterial.objects.create(
                course=course,
                title=title,
                material_type=material_type,
                description=description,
                file=file,
                uploaded_by=request.user,
            )

            messages.success(request, "Material uploaded successfully!")
            return redirect('course_materials', course_id=course.id)

    context = {
        'course': course,
        'materials': materials,
        'lecturer': request.user,
    }

    return render(request, 'accounts/course_materials.html', context)


# ── ADMIN DASHBOARD ───────────────────────────────────
@login_required(login_url='/login/')
def admin_dashboard(request):
    if request.user.role != 'admin':
        messages.error(request, 'You are not authorized to access the admin dashboard.')
        return redirect('dashboard')

    students = CustomUser.objects.filter(role='student')
    lecturers = CustomUser.objects.filter(role='lecturer')
    courses = Course.objects.all().order_by('-date_created')
    announcements = Announcement.objects.all().order_by('-posted_at')[:5]

    if request.method == 'POST' and 'change_password' in request.POST:
        old = request.POST.get('old_password')
        print("Old password field received:", bool(old))
        new1 = request.POST.get('new_password1')
        new2 = request.POST.get('new_password2')
        
        if request.user.check_password(old):
            if new1 == new2:
                request.user.set_password(new1)
                request.user.save()
                update_session_auth_hash(request, request.user)
                messages.success(request, "Password changed successfully!")
            else:
                messages.error(request, "New passwords don't match!")
        else:
            messages.error(request, "Old password is wrong!")
        return redirect('admin_dashboard')

    context = {
        'total_students': students.count(),
        'total_lecturers': lecturers.count(),
        'total_courses': courses.count(),
        'total_faculty': 3,
        'students': students,
        'lecturers': lecturers,
        'courses': courses,
        'announcements': announcements,
        'recent_students': students.order_by('-id')[:5],
        'recent_courses': courses[:5],
    }
    return render(request, 'accounts/admin_dashboard.html', context)

@login_required(login_url='/login/')
def admin_announcements(request):
    if request.user.role != 'admin':
        messages.error(request, 'You are not authorized to manage admin announcements.')
        return redirect('dashboard')
    
    announcements = Announcement.objects.all().order_by('-posted_at')
    courses = Course.objects.all()

    if request.method == 'POST':
        title = request.POST.get('title')
        body = request.POST.get('body')
        target = request.POST.get('target')
        course_id = request.POST.get('course')
        
        course_obj = None
        if course_id and target == 'course':
            course_obj = Course.objects.filter(id=course_id).first()

        Announcement.objects.create(
            title=title,
            body=body,
            target=target,
            course=course_obj,
            posted_by=request.user
        )
        return redirect('admin_announcements')
    return render(request, 'admin/announcements.html', {'announcements': announcements, 'courses': courses})
    

    
@login_required(login_url='/login/')
def delete_announcement(request, id):
    if request.user.role != 'admin':
        messages.error(request, 'You are not authorized to delete announcements.')
        return redirect('dashboard')

    if request.method != 'POST':
        return redirect('admin_announcements')

    Announcement.objects.filter(id=id).delete()
    return redirect('admin_announcements')


# ── ADMIN ACTIONS ───────────────────────────────────
from django.http import HttpResponse
import csv

@login_required
def add_student_admin(request):
    if request.user.role != 'admin':
        messages.error(request, "You are not authorized to add students.")
        return redirect('dashboard')

    if request.method == 'POST':
        admission = request.POST.get('admission_number')

        if CustomUser.objects.filter(admission_number=admission).exists():
            messages.error(request, "Admission number exists!")
        else:
            CustomUser.objects.create_user(
                username=admission,
                admission_number=admission,
                email=request.POST.get('email'),
                first_name=request.POST.get('first_name'),
                last_name=request.POST.get('last_name'),
                password=request.POST.get('password', 'Student123'),
                role='student',
                programme=request.POST.get('programme'),
                faculty=request.POST.get('faculty'),
            )

            messages.success(request, "Student added!")
            return redirect('admin_dashboard')

    return render(
        request,
        'accounts/add_user.html',
        {'role_type': 'Student', 'admin': request.user}
    )


@login_required
def add_lecturer_admin(request):
    if request.user.role != 'admin':
        messages.error(request, "You are not authorized to add lecturers.")
        return redirect('dashboard')

    if request.method == 'POST':
        admission = request.POST.get('admission_number')

        CustomUser.objects.create_user(
            username=admission,
            admission_number=admission,
            email=request.POST.get('email'),
            first_name=request.POST.get('first_name'),
            last_name=request.POST.get('last_name'),
            password=request.POST.get('password', 'Lecturer123'),
            role='lecturer',
            faculty=request.POST.get('faculty'),
        )

        messages.success(request, "Lecturer added!")
        return redirect('admin_dashboard')

    return render(
        request,
        'accounts/add_user.html',
        {'role_type': 'Lecturer', 'admin': request.user}
    )


@login_required(login_url='/login/')
def delete_user(request, user_id):
    if request.user.role != 'admin':
        messages.error(request, "You are not authorized to delete users.")
        return redirect('dashboard')

    if request.method != 'POST':
        messages.error(request, "Invalid request. User was not deleted.")
        return redirect('admin_dashboard')

    user_to_delete = get_object_or_404(CustomUser, id=user_id)

    if user_to_delete == request.user:
        messages.error(request, "You cannot delete your own account.")
        return redirect('admin_dashboard')

    user_to_delete.delete()
    messages.success(request, "User deleted.")
    return redirect('admin_dashboard')

@login_required
def export_students(request):
    if request.user.role != 'admin':
       messages.error(request, "You are not authorized to export student records.")
    return redirect('dashboard')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="students.csv"'
    writer = csv.writer(response)
    writer.writerow(['Admission No', 'Name', 'Email', 'Programme', 'Faculty'])
    for s in CustomUser.objects.filter(role='student'):
        writer.writerow([s.admission_number, s.get_full_name(), s.email, s.programme, s.faculty])
    return response

from django.shortcuts import get_object_or_404


@login_required(login_url='/login/')
def export_lecturers(request):
    if request.user.role != 'admin':
        messages.error(
            request,
            "You are not authorized to export lecturer records."
        )
        return redirect('dashboard')

    import openpyxl
    from io import BytesIO
    from django.http import HttpResponse

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Lecturers"
    ws.append([
        "Admission No", "Name", "Email",
        "Department", "Courses", "Status"
    ])

    lecturers = CustomUser.objects.filter(role='lecturer')

    for lec in lecturers:
        ws.append([
            lec.admission_number or "-",
            f"{lec.first_name} {lec.last_name}",
            lec.email,
            getattr(lec, 'department', '-') or "-",
            Course.objects.filter(lecturer=lec).count(),
            "Active" if lec.is_active else "Inactive"
        ])

    output = BytesIO()
    wb.save(output)
    output.seek(0)

    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=lecturers.xlsx'
    return response



@login_required(login_url='/login/')
def edit_user(request, user_id):
    if request.user.role != 'admin':
        messages.error(request, "You are not authorized to edit users.")
        return redirect('dashboard')

    user_obj = get_object_or_404(CustomUser, id=user_id)

    if request.method == 'POST':
        user_obj.first_name = request.POST.get('first_name')
        user_obj.last_name = request.POST.get('last_name')
        user_obj.email = request.POST.get('email')
        user_obj.faculty = request.POST.get('faculty')
        user_obj.programme = request.POST.get('programme')
        user_obj.year_of_study = (
            request.POST.get('year') or user_obj.year_of_study
        )

        status = request.POST.get('status')
        if status:
            user_obj.is_active = (status == 'Active')

        user_obj.save()
        messages.success(request, "User updated successfully.")
        return redirect('admin_dashboard')

    return render(
        request,
        'accounts/edit_user.html',
        {'edit_user': user_obj}
    )

@login_required
@login_required(login_url='/login/')
def attendance_view(request):
    records = Attendance.objects.filter(
        student=request.user
    ).select_related('course').order_by('-date')

    stats = Attendance.objects.filter(
        student=request.user
    ).values(
        'course__course_code', 'course__course_name'
    ).annotate(
        total   = Count('id'),
        present = Count('id', filter=Q(status='present')),
        absent  = Count('id', filter=Q(status='absent')),
        late    = Count('id', filter=Q(status='late')),
    ).order_by('course__course_code')

    for s in stats:
        s['percent'] = int(
            (s['present'] + s['late'] * 0.5) / s['total'] * 100
        ) if s['total'] > 0 else 0

    overall_present = records.filter(status='present').count()
    overall_absent  = records.filter(status='absent').count()
    overall_total   = records.count()
    overall_percent = int(
        overall_present / overall_total * 100
    ) if overall_total > 0 else 0

    return render(request, 'accounts/attendance.html', {
        'records'         : records,
        'stats'           : stats,
        'overall_percent' : overall_percent,
        'overall_total'   : overall_total,
        'overall_present' : overall_present,
        'overall_absent'  : overall_absent,
    })

@login_required(login_url='/login/')
def mark_attendance_view(request):
    if request.user.role != 'lecturer':
        messages.error(request, "You are not authorized.")
        return redirect('login')

    lecturer       = request.user
    courses        = Course.objects.filter(lecturer=lecturer, is_active=True)
    selected_course = request.GET.get('course')
    selected_date   = request.GET.get('date', str(date.today()))

    students = None
    existing = {}

    if selected_course:
        students = CustomUser.objects.filter(
            role='student',
            courses_enrolled__id=selected_course,
            is_active=True
        ).order_by('first_name')

        att = Attendance.objects.filter(
            course_id=selected_course,
            date=selected_date
        )
        existing = {a.student_id: a.status for a in att}

    if request.method == 'POST':
        course_id = request.POST.get('course_id')
        att_date  = request.POST.get('att_date')

        for key, value in request.POST.items():
            if key.startswith('status_'):
                student_id = key.split('_')[1]
                Attendance.objects.update_or_create(
                    student_id = student_id,
                    course_id  = course_id,
                    date       = att_date,
                    defaults   = {
                        'status'    : value,
                        'marked_by' : request.user
                    }
                )

        messages.success(request, f"Attendance marked successfully for {att_date}!")
        return redirect(f"/attendance/mark/?course={course_id}&date={att_date}")

    return render(request, 'accounts/mark_attendance.html', {
        'courses'         : courses,
        'students'        : students,
        'selected_course' : selected_course,
        'selected_date'   : selected_date,
        'existing'        : existing,
        'lecturer'        : lecturer,
    })


# ── GRADE ENTRY ───────────────────────────────────────

@login_required(login_url='/login/')
def grade_entry(request, student_id, course_id):
    if request.user.role != 'lecturer':
        messages.error(request, "You are not authorized.")
        return redirect('login')

    student = get_object_or_404(CustomUser, id=student_id)
    course = get_object_or_404(Course, id=course_id)

    if course.lecturer_id != request.user.id:
        messages.error(
            request,
            "You are not authorized to grade this course."
        )
        return redirect('lecturer_dashboard')

    if not course.students.filter(id=student.id).exists():
        messages.error(
            request,
            "This student is not enrolled in this course."
        )
        return redirect('lecturer_dashboard')

    grade, created = Grade.objects.get_or_create(
        student=student,
        course=course,
        defaults={'entered_by': request.user}
    )

    if request.method == 'POST':
        cat1 = request.POST.get('cat1', 0)
        cat2 = request.POST.get('cat2', 0)
        assignment_marks = request.POST.get('assignment_marks', 0)
        exam = request.POST.get('exam', 0)

        try:
            grade.cat1 = float(cat1)
            grade.cat2 = float(cat2)
            grade.assignment_marks = float(assignment_marks)
            grade.exam = float(exam)
            grade.entered_by = request.user
            grade.save()

            messages.success(
                request,
                f"Grades saved successfully for "
                f"{student.get_full_name()} — {course.course_code}!"
            )
            return redirect('lecturer_dashboard')

        except ValueError:
            messages.error(request, "Please enter valid numbers.")

    context = {
        'student': student,
        'course': course,
        'grade': grade,
        'lecturer': request.user,
    }
    return render(request, 'accounts/grade_entry.html', context)


@login_required(login_url='/login/')
def profile(request):
    user = request.user

    if request.method == 'POST':
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=user
        )

        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProfileForm(instance=user)

    return render(request, 'accounts/profile.html', {
        'user': user,
        'form': form,
    })




# ── LOGOUT ────────────────────────────────────────────
def logout(request):
    auth_logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')