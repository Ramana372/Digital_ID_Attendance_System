import django_filters
from django import forms
from .models import Attendance

class AttendenceFilter(django_filters.FilterSet):
    date = django_filters.DateFilter(
        field_name='date',
        lookup_expr='exact',
        widget=forms.DateInput(attrs={'type': 'date'})
    )
    status = django_filters.CharFilter(field_name='status', lookup_expr='icontains')
    student = django_filters.CharFilter(field_name='student__registration_id', lookup_expr='icontains')
    course = django_filters.CharFilter(field_name='course__course_id', lookup_expr='icontains')

    class Meta:
        model = Attendance
        fields = ['date', 'status', 'student', 'course']

