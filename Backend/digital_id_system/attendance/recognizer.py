from .models import Student

def Recognizer(details):
    """
    Stub recognizer for demo:
      - details dict contains 'branch', 'year', 'section', 'period', 'faculty'
      - returns list of registration_id strings that are "recognized"
    For demo convenience, we return all students in the class (so they appear Present).
    Replace with an actual recognizer that returns recognized registration_ids.
    """
    branch = details.get('branch')
    year = details.get('year')
    section = details.get('section')
    students = Student.objects.filter(branch=branch, year=year, section=section)
    return list(students.values_list('registration_id', flat=True))
