from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from accounts import views



urlpatterns = [
    path('',                         views.home,               name='home'),
    path('login/',                   views.login,              name='login'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('register/',                views.register,           name='register'),
    path('logout/',                  views.logout,             name='logout'),

    # DASHBOARDS - These match your login redirect
    path('dashboard/',               views.dashboard,          name='dashboard'),
    path('lecturer-dashboard/',      views.lecturer_dashboard, name='lecturer_dashboard'),
    path('admin-dashboard/',         views.admin_dashboard,    name='admin_dashboard'),

    # LECTURER ACTIONS
    path('create-assignment/',       views.create_assignment,  name='create_assignment'),
    path('post-announcement/',       views.post_announcement,  name='post_announcement'),
    path('assignment/<int:assignment_id>/',        views.view_assignment,   name='view_assignment'),
    path('grade-entry/<int:student_id>/<int:course_id>/', views.grade_entry, name='grade_entry'),
    path('grade-submission/<int:submission_id>/',  views.grade_submission,  name='grade_submission'),
    path('course-materials/<int:course_id>/', views.course_materials, name='course_materials'),

    # STUDENT ACTIONS
    path('submit-assignment/<int:assignment_id>/', views.submit_assignment, name='submit_assignment'),

    # ADMIN ACTIONS
    path('admin-dashboard/add-student/', views.add_student_admin, name='add_student_admin'),
    path('admin-dashboard/add-lecturer/', views.add_lecturer_admin, name='add_lecturer_admin'),
    path('admin-dashboard/delete/<int:user_id>/', views.delete_user, name='delete_user'),
    path('admin-dashboard/edit/<int:user_id>/', views.edit_user, name='edit_user'),
    path('admin-dashboard/export/', views.export_students, name='export_students'),
    path('admin-dashboard/export-lecturers/', views.export_lecturers, name='export_lecturers'),
    path('admin-dashboard/add-course/', views.add_course, name='add_course'),
    path('admin-dashboard/edit-course/<int:id>/', views.edit_course, name='edit_course'),
    path('admin-dashboard/delete-course/<int:id>/', views.delete_course, name='delete_course'),
    path('admin-dashboard/export-courses/', views.export_courses, name='export_courses'),
    path('admin-announcements/', views.admin_announcements, name='admin_announcements'),
    path('admin-announcements/delete/<int:id>/', views.delete_announcement, name='delete_announcement'),
    path('profile/', views.profile, name='profile'),
    path('attendance/', views.attendance_view, name='attendance'),
    path('attendance/mark/', views.mark_attendance_view, name='mark_attendance'),
    path('admin/', admin.site.urls),
    ]

urlpatterns += static(settings.MEDIA_URL,  document_root=settings.MEDIA_ROOT)
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
