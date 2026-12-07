from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin



class CustomUserManager(BaseUserManager):

    def create_user(self, username, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'admin')
        return self.create_user(username, email, password, **extra_fields)



class CustomUser(AbstractBaseUser, PermissionsMixin):

    ROLE_CHOICES = [
        ('student',  'Student'),
        ('lecturer', 'Lecturer'),
        ('admin',    'Admin'),
    ]

    FACULTY_CHOICES = [
        ('computing', 'School of Computing'),
        ('business',  'School of Business'),
        ('education', 'School of Education'),
    ]

    PROGRAMME_CHOICES = [
        ('bsc_cs', 'BSC Computer Science'),
        ('it',     'Information Technology'),
        ('se',     'Software Engineering'),
        ('bis',    'Business Information Systems'),
        ('cyber',  'Cyber Security and Computer Networks'),
    ]

    YEAR_CHOICES = [
        ('1', 'Year 1'),
        ('2', 'Year 2'),
        ('3', 'Year 3'),
        ('4', 'Year 4'),
    ]

    SEMESTER_CHOICES = [
        ('1', 'Semester 1'),
        ('2', 'Semester 2'),
    ]

    
    username        = models.CharField(max_length=50, unique=True)
    email           = models.EmailField(unique=True)
    first_name      = models.CharField(max_length=50)
    last_name       = models.CharField(max_length=50)
    phone           = models.CharField(max_length=15, blank=True, null=True)
    role            = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)
    date_joined     = models.DateTimeField(auto_now_add=True)
    is_active       = models.BooleanField(default=True)
    is_staff        = models.BooleanField(default=False)

    
    admission_number = models.CharField(max_length=20, blank=True, null=True, unique=True)
    faculty          = models.CharField(max_length=20, choices=FACULTY_CHOICES, blank=True, null=True)
    programme        = models.CharField(max_length=20, choices=PROGRAMME_CHOICES, blank=True, null=True)
    year_of_study    = models.CharField(max_length=1, choices=YEAR_CHOICES, blank=True, null=True)
    semester         = models.CharField(max_length=1, choices=SEMESTER_CHOICES, blank=True, null=True)

    
    staff_id         = models.CharField(max_length=20, blank=True, null=True, unique=True)
    department       = models.CharField(max_length=100, blank=True, null=True)
    specialisation   = models.CharField(max_length=100, blank=True, null=True)

    objects = CustomUserManager()

    USERNAME_FIELD  = 'username'
    REQUIRED_FIELDS = ['email']
    
    def __str__(self):
        return self.first_name or self.username

    

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"


class Course(models.Model):

    FACULTY_CHOICES = [
        ('computing', 'School of Computing'),
        ('business',  'School of Business'),
        ('education', 'School of Education'),
    ]

    YEAR_CHOICES = [
        ('1', 'Year 1'),
        ('2', 'Year 2'),
        ('3', 'Year 3'),
        ('4', 'Year 4'),
    ]

    SEMESTER_CHOICES = [
        ('1', 'Semester 1'),
        ('2', 'Semester 2'),
    ]

    course_code   = models.CharField(max_length=20, unique=True)
    course_name   = models.CharField(max_length=200)
    description   = models.TextField(blank=True, null=True)
    faculty       = models.CharField(max_length=20, choices=FACULTY_CHOICES)
    year          = models.CharField(max_length=1, choices=YEAR_CHOICES)
    semester      = models.CharField(max_length=1, choices=SEMESTER_CHOICES)
    lecturer      = models.ForeignKey(CustomUser, on_delete=models.SET_NULL,
                                      null=True, related_name='courses_teaching')
    students      = models.ManyToManyField(CustomUser, related_name='courses_enrolled',
                                           blank=True)
    date_created  = models.DateTimeField(auto_now_add=True)
    is_active     = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.course_code} — {self.course_name}"

    def total_students(self):
        return self.students.count()



class CourseMaterial(models.Model):

    TYPE_CHOICES = [
        ('notes',       'Lecture Notes'),
        ('slides',      'Slides'),
        ('video',       'Video'),
        ('assignment',  'Assignment'),
        ('other',       'Other'),
    ]

    course       = models.ForeignKey(Course, on_delete=models.CASCADE,
                                     related_name='materials')
    title        = models.CharField(max_length=200)
    material_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='notes')
    file         = models.FileField(upload_to='course_materials/', blank=True, null=True)
    description  = models.TextField(blank=True, null=True)
    uploaded_by  = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True)
    uploaded_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.course.course_code})"



class Assignment(models.Model):

    course       = models.ForeignKey(Course, on_delete=models.CASCADE,
                                     related_name='assignments')
    title        = models.CharField(max_length=200)
    description  = models.TextField()
    file         = models.FileField(upload_to='assignments/', blank=True, null=True)
    max_marks    = models.IntegerField(default=100)
    due_date     = models.DateTimeField()
    created_by   = models.ForeignKey(CustomUser, on_delete=models.SET_NULL,
                                     null=True, related_name='assignments_created')
    created_at   = models.DateTimeField(auto_now_add=True)
    is_active    = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} — {self.course.course_code}"



class Submission(models.Model):

    STATUS_CHOICES = [
        ('submitted', 'Submitted'),
        ('graded',    'Graded'),
        ('late',      'Late Submission'),
    ]

    assignment   = models.ForeignKey(Assignment, on_delete=models.CASCADE,
                                     related_name='submissions')
    student      = models.ForeignKey(CustomUser, on_delete=models.CASCADE,
                                     related_name='submissions')
    file         = models.FileField(upload_to='submissions/')
    comment      = models.TextField(blank=True, null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES,
                                    default='submitted')
    marks        = models.IntegerField(blank=True, null=True)
    feedback     = models.TextField(blank=True, null=True)
    graded_by    = models.ForeignKey(CustomUser, on_delete=models.SET_NULL,
                                     null=True, related_name='submissions_graded')
    graded_at    = models.DateTimeField(blank=True, null=True)

    class Meta:
        unique_together = ('assignment', 'student')

    def __str__(self):
        return f"{self.student.get_full_name()} — {self.assignment.title}"



class Grade(models.Model):

    student   = models.ForeignKey(CustomUser, on_delete=models.CASCADE,
                                  related_name='grades')
    course    = models.ForeignKey(Course, on_delete=models.CASCADE,
                                  related_name='grades')
    cat1      = models.FloatField(default=0)
    cat2      = models.FloatField(default=0)
    assignment_marks = models.FloatField(default=0)
    exam      = models.FloatField(default=0)
    total     = models.FloatField(default=0)
    grade     = models.CharField(max_length=5, blank=True, null=True)
    entered_by = models.ForeignKey(CustomUser, on_delete=models.SET_NULL,
                                   null=True, related_name='grades_entered')
    entered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'course')

    def save(self, *args, **kwargs):
        # Auto calculate total and grade
        self.total = self.cat1 + self.cat2 + self.assignment_marks + self.exam
        if self.total >= 70:
            self.grade = 'A'
        elif self.total >= 60:
            self.grade = 'B+'
        elif self.total >= 55:
            self.grade = 'B'
        elif self.total >= 50:
            self.grade = 'C+'
        elif self.total >= 45:
            self.grade = 'C'
        elif self.total >= 40:
            self.grade = 'D+'
        else:
            self.grade = 'F'
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.student.get_full_name()} — {self.course.course_code} — {self.grade}"



class Announcement(models.Model):

    TARGET_CHOICES = [
        ('all',       'All Users'),
        ('students',  'All Students'),
        ('lecturers', 'All Lecturers'),
        ('course',    'Specific Course'),
    ]

    title       = models.CharField(max_length=200)
    body        = models.TextField()
    target      = models.CharField(max_length=20, choices=TARGET_CHOICES, default='all')
    course      = models.ForeignKey(Course, on_delete=models.SET_NULL,
                                    null=True, blank=True, related_name='announcements')
    posted_by   = models.ForeignKey(CustomUser, on_delete=models.SET_NULL,
                                    null=True, related_name='announcements_posted')
    posted_at   = models.DateTimeField(auto_now_add=True)
    is_active   = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.title} — {self.posted_at.strftime('%d %b %Y')}"

class Timetable(models.Model):

    DAY_CHOICES = [
        ('monday',    'Monday'),
        ('tuesday',   'Tuesday'),
        ('wednesday', 'Wednesday'),
        ('thursday',  'Thursday'),
        ('friday',    'Friday'),
    ]

    course     = models.ForeignKey(Course, on_delete=models.CASCADE,
                                   related_name='timetable')
    day        = models.CharField(max_length=15, choices=DAY_CHOICES)
    start_time = models.TimeField()
    end_time   = models.TimeField()
    venue      = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.course.course_code} — {self.day} {self.start_time}–{self.end_time}"
    
    
class Faculty(models.Model):

    name         = models.CharField(max_length=100, unique=True)
    code         = models.CharField(max_length=10, unique=True)
    description  = models.TextField(blank=True, null=True)
    head         = models.ForeignKey(CustomUser, on_delete=models.SET_NULL,
                                     null=True, blank=True, related_name='faculty_head')
    date_created = models.DateTimeField(auto_now_add=True)
    is_active    = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Faculties"



class Programme(models.Model):

    DURATION_CHOICES = [
        ('2', '2 Years'),
        ('3', '3 Years'),
        ('4', '4 Years'),
    ]

    name         = models.CharField(max_length=200, unique=True)
    code         = models.CharField(max_length=20, unique=True)
    faculty      = models.ForeignKey(Faculty, on_delete=models.CASCADE,
                                     related_name='programmes')
    duration     = models.CharField(max_length=1, choices=DURATION_CHOICES, default='4')
    description  = models.TextField(blank=True, null=True)
    is_active    = models.BooleanField(default=True)
    date_created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.code} — {self.name}"



class CourseRegistration(models.Model):

    STATUS_CHOICES = [
        ('registered', 'Registered'),
        ('dropped',    'Dropped'),
        ('completed',  'Completed'),
    ]

    SEMESTER_CHOICES = [
        ('1', 'Semester 1'),
        ('2', 'Semester 2'),
    ]

    student      = models.ForeignKey(CustomUser, on_delete=models.CASCADE,
                                     related_name='course_registrations')
    course       = models.ForeignKey(Course, on_delete=models.CASCADE,
                                     related_name='registrations')
    academic_year = models.CharField(max_length=10, default='2025/2026')
    semester     = models.CharField(max_length=1, choices=SEMESTER_CHOICES, default='1')
    status       = models.CharField(max_length=15, choices=STATUS_CHOICES,
                                    default='registered')
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'course', 'academic_year', 'semester')
        verbose_name = "Course Registration"

    def __str__(self):
        return f"{self.student.get_full_name()} — {self.course.course_code} ({self.academic_year})"



class Attendance(models.Model):

    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent',  'Absent'),
        ('late',    'Late'),
        ('excused', 'Excused'),
    ]

    student      = models.ForeignKey(CustomUser, on_delete=models.CASCADE,
                                     related_name='attendance')
    course       = models.ForeignKey(Course, on_delete=models.CASCADE,
                                     related_name='attendance')
    date         = models.DateField()
    status       = models.CharField(max_length=10, choices=STATUS_CHOICES,
                                    default='present')
    marked_by    = models.ForeignKey(CustomUser, on_delete=models.SET_NULL,
                                     null=True, related_name='attendance_marked')
    remarks      = models.CharField(max_length=200, blank=True, null=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']  # or ['-id'] if you don't have date

    

    def __str__(self):
        return f"{self.student.get_full_name()} — {self.course.course_code} — {self.date} — {self.status}"

    
    