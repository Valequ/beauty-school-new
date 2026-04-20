from django.urls import path

from users import admin_views, views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('profile/', views.profile_view, name='profile'),
    path('logout/', views.logout_view, name='logout'),
    path('password-recovery/', views.password_recovery_view, name='password_recovery'),

    path('admin-dashboard/', admin_views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/export/orders.csv', admin_views.export_orders_csv, name='export_orders_csv'),
    path('admin-dashboard/export/users.csv', admin_views.export_users_csv, name='export_users_csv'),
    path('admin-dashboard/export/reviews.csv', admin_views.export_reviews_csv, name='export_reviews_csv'),
    path('admin-dashboard/export/callbacks.csv', admin_views.export_callbacks_csv, name='export_callbacks_csv'),
    path('admin-dashboard/export/consultations.csv', admin_views.export_consultations_csv, name='export_consultations_csv'),
]
