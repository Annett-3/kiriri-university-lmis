from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    CustomUser, Course, CourseMaterial,
    Assignment, Submission, Grade,
    Announcement, Timetable, Faculty,
    Programme, CourseRegistration, Attendance
)

# ── CUSTOM USER ──
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display  = ('username', 'first_name', 'last_name', 'email', 'role', 'is_active')
    list_filter   = ('role', 'faculty', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering      = ('username',)

    fieldsets = (
        ('Login Info',    {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'phone', 'profile_picture')}),
        ('Role',          {'fields': ('role',)}),
        ('Student Info',  {'fields': ('admission_number', 'faculty', 'programme', 'year_of_study', 'semester')}),
        ('Lecturer Info', {'fields': ('staff_id', 'department', 'specialisation')}),
        ('Permissions',   {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields' : ('username', 'email', 'password1', 'password2', 'role'),
        }),
    )

# ── FACULTY ──
@admin.register(Faculty)
class FacultyAdmin(admin.ModelAdmin):
    list_display  = ('name', 'code', 'is_active')
    search_fields = ('name', 'code')

# ── PROGRAMME ──
@admin.register(Programme)
class ProgrammeAdmin(admin.ModelAdmin):
    list_display  = ('code', 'name', 'faculty', 'duration', 'is_active')
    list_filter   = ('faculty', 'is_active')
    search_fields = ('name', 'code')

# ── COURSE ──
@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display  = ('course_code', 'course_name', 'faculty', 'lecturer', 'year', 'semester', 'is_active')
    list_filter   = ('faculty', 'year', 'semester', 'is_active')
    search_fields = ('course_code', 'course_name')
    filter_horizontal = ('students',)

# ── COURSE MATERIAL ──
@admin.register(CourseMaterial)
class CourseMaterialAdmin(admin.ModelAdmin):
    list_display  = ('title', 'course', 'material_type', 'uploaded_by', 'uploaded_at')
    list_filter   = ('material_type',)
    search_fields = ('title', 'course__course_code')

# ── ASSIGNMENT ──
@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display  = ('title', 'course', 'max_marks', 'due_date', 'is_active')
    list_filter   = ('is_active', 'course')
    search_fields = ('title',)

# ── SUBMISSION ──
@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display  = ('student', 'assignment', 'submitted_at', 'status', 'marks')
    list_filter   = ('status',)
    search_fields = ('student__first_name', 'assignment__title')

# ── GRADE ──
@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display  = ('student', 'course', 'cat1', 'cat2', 'exam', 'total', 'grade')
    list_filter   = ('course', 'grade')
    search_fields = ('student__first_name', 'course__course_code')
# ── ANNOUNCEMENT ──
@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ['title', 'target', 'course', 'posted_by', 'posted_at', 'is_active']
    list_filter = ['target', 'is_active']
    search_fields = ['title', 'body']

# ── TIMETABLE ──
@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display  = ('course', 'day', 'start_time', 'end_time', 'venue')
    list_filter   = ('day',)
    search_fields = ('course__course_code', 'venue')

# ── COURSE REGISTRATION ──
@admin.register(CourseRegistration)
class CourseRegistrationAdmin(admin.ModelAdmin):
    list_display  = ('student', 'course', 'academic_year', 'semester', 'status')
    list_filter   = ('status', 'semester', 'academic_year')
    search_fields = ('student__first_name', 'course__course_code')

# ── ATTENDANCE ──
@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display  = ('student', 'course', 'date', 'status', 'marked_by')
    list_filter   = ('status', 'course')
    search_fields = ('student__first_name', 'course__course_code')

# Register your models here.
