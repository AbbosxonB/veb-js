from django.shortcuts import render, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db import transaction
from django.db.models import Q
from django.core.paginator import Paginator
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.forms.models import model_to_dict
from django.http import HttpResponse
from django.core import serializers
import json
import pandas as pd
from .models import (
    CustomUser, Group, Subject, SubjectGroup, Student, Exam, Question, 
    StudentResult, StudentAnswer, Notification
)


# Login view
def user_login(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        username = data.get('username')
        password = data.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return JsonResponse({
                'success': True,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'role': user.role,
                    'is_active': user.is_active
                }
            })
        else:
            return JsonResponse({'success': False, 'error': 'Invalid credentials'}, status=400)
    
    return JsonResponse({'success': False, 'error': 'Method not allowed'}, status=405)


# Dashboard views based on user role
@login_required
def dashboard(request):
    user = request.user
    
    if user.role == 'admin':
        return admin_dashboard(request)
    elif user.role == 'teacher':
        return teacher_dashboard(request)
    elif user.role == 'student':
        return student_dashboard(request)
    else:
        return JsonResponse({'error': 'Invalid user role'}, status=400)


def admin_dashboard(request):
    """Admin dashboard with all system statistics"""
    stats = {
        'total_users': CustomUser.objects.count(),
        'total_students': CustomUser.objects.filter(role='student').count(),
        'total_teachers': CustomUser.objects.filter(role='teacher').count(),
        'total_exams': Exam.objects.count(),
        'total_groups': Group.objects.count(),
        'total_subjects': Subject.objects.count(),
        'recent_results': StudentResult.objects.select_related('student', 'exam').order_by('-started_at')[:10]
    }
    
    return JsonResponse({
        'role': 'admin',
        'stats': stats
    })


def teacher_dashboard(request):
    """Teacher dashboard with their subjects and exams"""
    user = request.user
    exams = Exam.objects.filter(created_by=user).select_related('subject')
    
    stats = {
        'total_exams': exams.count(),
        'total_students_in_subjects': Student.objects.filter(
            group__subjectgroup__subject__teacher=user
        ).distinct().count(),
        'recent_exams': [
            {
                'id': exam.id,
                'title': exam.title,
                'subject': exam.subject.name,
                'status': exam.status,
                'created_at': exam.created_at.isoformat()
            }
            for exam in exams.order_by('-created_at')[:10]
        ]
    }
    
    return JsonResponse({
        'role': 'teacher',
        'stats': stats
    })


def student_dashboard(request):
    """Student dashboard with available exams and results"""
    user = request.user
    
    # Get student's group
    student = Student.objects.filter(user=user).first()
    group = student.group if student else None
    
    # Get available exams for this student's group
    available_exams = []
    if group:
        # Get subjects for this group
        subject_ids = SubjectGroup.objects.filter(group=group).values_list('subject_id', flat=True)
        
        # Get exams for these subjects that are open and active
        available_exams = Exam.objects.filter(
            subject_id__in=subject_ids,
            status='open'
        ).select_related('subject').exclude(
            # Exclude exams the student has already taken (unless they have retake permission)
            id__in=StudentResult.objects.filter(
                student=user,
                exam__id__in=Exam.objects.filter(subject_id__in=subject_ids, status='open')
            ).values_list('exam_id', flat=True)
        )
    
    # Get student's results
    results = StudentResult.objects.filter(student=user).select_related('exam', 'exam__subject').order_by('-started_at')
    
    stats = {
        'available_exams': [
            {
                'id': exam.id,
                'title': exam.title,
                'subject': exam.subject.name,
                'duration': exam.duration_minutes,
                'points_per_question': exam.points_per_question,
                'created_at': exam.created_at.isoformat()
            }
            for exam in available_exams
        ],
        'results': [
            {
                'id': result.id,
                'exam_title': result.exam.title,
                'exam_subject': result.exam.subject.name,
                'score': result.score,
                'total_questions': result.total_questions,
                'correct_answers': result.correct_answers,
                'attempt_number': result.attempt_number,
                'started_at': result.started_at.isoformat(),
                'completed_at': result.completed_at.isoformat() if result.completed_at else None
            }
            for result in results
        ]
    }
    
    return JsonResponse({
        'role': 'student',
        'stats': stats
    })


# Exam management views (for teachers)
@login_required
@require_http_methods(["GET", "POST"])
def manage_exams(request):
    if request.user.role != 'teacher':
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    if request.method == 'POST':
        # Create new exam
        data = json.loads(request.body)
        
        try:
            subject = Subject.objects.get(id=data['subject_id'], teacher=request.user)
        except Subject.DoesNotExist:
            return JsonResponse({'error': 'Subject not found or not owned by user'}, status=400)
        
        exam = Exam.objects.create(
            title=data['title'],
            subject=subject,
            duration_minutes=data['duration_minutes'],
            points_per_question=data.get('points_per_question', 1),
            status=data.get('status', 'closed'),
            start_date=data.get('start_date'),
            end_date=data.get('end_date'),
            created_by=request.user
        )
        
        return JsonResponse({
            'success': True,
            'exam': {
                'id': exam.id,
                'title': exam.title,
                'subject': exam.subject.name,
                'duration_minutes': exam.duration_minutes,
                'status': exam.status
            }
        })
    
    # GET request - list exams
    exams = Exam.objects.filter(created_by=request.user).select_related('subject')
    exam_list = [
        {
            'id': exam.id,
            'title': exam.title,
            'subject': exam.subject.name,
            'duration_minutes': exam.duration_minutes,
            'points_per_question': exam.points_per_question,
            'status': exam.status,
            'start_date': exam.start_date.isoformat() if exam.start_date else None,
            'end_date': exam.end_date.isoformat() if exam.end_date else None,
            'created_at': exam.created_at.isoformat()
        }
        for exam in exams
    ]
    
    return JsonResponse({'exams': exam_list})


@login_required
@require_http_methods(["PUT", "DELETE"])
def exam_detail(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    
    if request.user.role != 'teacher' or exam.created_by != request.user:
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    if request.method == 'PUT':
        # Update exam
        data = json.loads(request.body)
        
        exam.title = data.get('title', exam.title)
        exam.duration_minutes = data.get('duration_minutes', exam.duration_minutes)
        exam.points_per_question = data.get('points_per_question', exam.points_per_question)
        exam.status = data.get('status', exam.status)
        exam.start_date = data.get('start_date', exam.start_date)
        exam.end_date = data.get('end_date', exam.end_date)
        
        exam.save()
        
        return JsonResponse({
            'success': True,
            'exam': {
                'id': exam.id,
                'title': exam.title,
                'duration_minutes': exam.duration_minutes,
                'status': exam.status
            }
        })
    
    elif request.method == 'DELETE':
        # Only allow deletion if no results exist for this exam
        if StudentResult.objects.filter(exam=exam).exists():
            return JsonResponse({
                'error': 'Cannot delete exam with existing results'
            }, status=400)
        
        exam.delete()
        return JsonResponse({'success': True})


# Question management views
@login_required
@require_http_methods(["POST"])
def import_questions(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    
    if request.user.role != 'teacher' or exam.created_by != request.user:
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    if request.FILES.get('file'):
        file = request.FILES['file']
        
        try:
            # Read Excel file
            df = pd.read_excel(file)
            
            # Validate required columns
            required_columns = ['Savol', 'A', 'B', 'C', 'D', 'To\'g\'ri']
            if not all(col in df.columns for col in required_columns):
                return JsonResponse({
                    'error': f'Missing required columns. Required: {required_columns}'
                }, status=400)
            
            # Validate correct options
            valid_options = ['A', 'B', 'C', 'D']
            invalid_rows = df[~df['To\'g\'ri'].isin(valid_options)]
            if not invalid_rows.empty:
                return JsonResponse({
                    'error': f'Invalid correct options in rows: {invalid_rows.index.tolist()}. Must be A, B, C, or D.'
                }, status=400)
            
            # Create questions in a transaction
            with transaction.atomic():
                for index, row in df.iterrows():
                    Question.objects.create(
                        exam=exam,
                        text=str(row['Savol']),
                        option_a=str(row['A']),
                        option_b=str(row['B']),
                        option_c=str(row['C']),
                        option_d=str(row['D']),
                        correct_option=str(row['To\'g\'ri']),
                        order=index
                    )
            
            return JsonResponse({
                'success': True,
                'message': f'Successfully imported {len(df)} questions'
            })
            
        except Exception as e:
            return JsonResponse({
                'error': f'Error processing file: {str(e)}'
            }, status=400)
    
    return JsonResponse({'error': 'No file provided'}, status=400)


@login_required
def exam_questions(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    
    if request.user.role == 'teacher':
        if exam.created_by != request.user:
            return JsonResponse({'error': 'Permission denied'}, status=403)
    elif request.user.role == 'student':
        # Check if student can access this exam
        student = Student.objects.filter(user=request.user).first()
        if not student or not student.group:
            return JsonResponse({'error': 'Student not assigned to a group'}, status=403)
        
        if not SubjectGroup.objects.filter(
            subject=exam.subject,
            group=student.group
        ).exists():
            return JsonResponse({'error': 'Exam not available for your group'}, status=403)
    
    questions = Question.objects.filter(exam=exam).order_by('order')
    questions_data = [
        {
            'id': q.id,
            'text': q.text,
            'option_a': q.option_a,
            'option_b': q.option_b,
            'option_c': q.option_c,
            'option_d': q.option_d,
            'order': q.order
        }
        for q in questions
    ]
    
    return JsonResponse({'questions': questions_data})


# Exam taking views
@login_required
def start_exam(request, exam_id):
    exam = get_object_or_404(Exam, id=exam_id)
    
    if request.user.role != 'student':
        return JsonResponse({'error': 'Only students can take exams'}, status=403)
    
    # Check if student is in the right group for this exam
    student = Student.objects.filter(user=request.user).first()
    if not student or not student.group:
        return JsonResponse({'error': 'Student not assigned to a group'}, status=403)
    
    if not SubjectGroup.objects.filter(
        subject=exam.subject,
        group=student.group
    ).exists():
        return JsonResponse({'error': 'Exam not available for your group'}, status=403)
    
    # Check if exam is active
    if not exam.is_active:
        return JsonResponse({'error': 'Exam is not active'}, status=400)
    
    # Check if student has already taken this exam (unless they have retake permission)
    existing_result = StudentResult.objects.filter(
        student=request.user,
        exam=exam
    ).order_by('-attempt_number').first()
    
    if existing_result and existing_result.attempt_number >= 1:
        # Check if admin has granted retake permission (for now, we'll allow if attempt < 3)
        # In a real system, we'd check for explicit retake permission
        if existing_result.attempt_number >= 3:  # Limit to 3 attempts for demo
            return JsonResponse({'error': 'You have reached the maximum number of attempts'}, status=400)
    
    # Calculate attempt number
    attempt_number = 1
    if existing_result:
        attempt_number = existing_result.attempt_number + 1
    
    # Create a new result
    result = StudentResult.objects.create(
        student=request.user,
        exam=exam,
        attempt_number=attempt_number,
        total_questions=exam.questions.count(),
        correct_answers=0,
        score=0.0
    )
    
    # Get random questions (25 or all if less than 25)
    all_questions = list(exam.questions.all())
    import random
    random.shuffle(all_questions)
    
    # Take only 25 questions if there are more
    selected_questions = all_questions[:25] if len(all_questions) > 25 else all_questions
    
    # Randomize options for each question
    questions_data = []
    for q in selected_questions:
        options = [
            {'key': 'A', 'text': q.option_a},
            {'key': 'B', 'text': q.option_b},
            {'key': 'C', 'text': q.option_c},
            {'key': 'D', 'text': q.option_d}
        ]
        random.shuffle(options)
        
        questions_data.append({
            'id': q.id,
            'text': q.text,
            'options': options,
            'start_time': timezone.now().isoformat()
        })
    
    return JsonResponse({
        'success': True,
        'result_id': result.id,
        'exam_title': exam.title,
        'duration_minutes': exam.duration_minutes,
        'questions': questions_data,
        'attempt_number': attempt_number
    })


@login_required
def submit_exam(request, result_id):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    result = get_object_or_404(StudentResult, id=result_id)
    
    if request.user != result.student:
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    if result.completed_at:  # Already submitted
        return JsonResponse({'error': 'Exam already submitted'}, status=400)
    
    data = json.loads(request.body)
    answers = data.get('answers', [])
    
    correct_count = 0
    total_score = 0.0
    
    with transaction.atomic():
        for answer_data in answers:
            question_id = answer_data.get('question_id')
            selected_option = answer_data.get('selected_option')
            
            try:
                question = result.exam.questions.get(id=question_id)
            except Question.DoesNotExist:
                continue  # Skip invalid question
            
            # Create or update answer
            student_answer, created = StudentAnswer.objects.get_or_create(
                result=result,
                question=question,
                defaults={
                    'selected_option': selected_option or '',
                    'is_correct': selected_option == question.correct_option
                }
            )
            
            if not created:
                # Update if it's an update
                student_answer.selected_option = selected_option or ''
                student_answer.is_correct = selected_option == question.correct_option
                student_answer.save()
            
            if student_answer.is_correct:
                correct_count += 1
        
        # Calculate final score
        total_score = correct_count * result.exam.points_per_question
        
        # Update result
        result.correct_answers = correct_count
        result.score = total_score
        result.completed_at = timezone.now()
        result.time_spent_seconds = data.get('time_spent', 0)
        result.save()
    
    return JsonResponse({
        'success': True,
        'score': total_score,
        'correct_answers': correct_count,
        'total_questions': result.total_questions
    })


# Group management (admin only)
@staff_member_required
def manage_groups(request):
    if request.user.role != 'admin':
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    if request.method == 'POST':
        data = json.loads(request.body)
        group, created = Group.objects.get_or_create(name=data['name'])
        
        if created:
            return JsonResponse({'success': True, 'group': {'id': group.id, 'name': group.name}})
        else:
            return JsonResponse({'success': False, 'error': 'Group already exists'}, status=400)
    
    groups = Group.objects.all()
    return JsonResponse({
        'groups': [{'id': g.id, 'name': g.name} for g in groups]
    })


# Student import (admin only)
@staff_member_required
def import_students(request):
    if request.user.role != 'admin':
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        
        try:
            df = pd.read_excel(file)
            
            required_columns = ['Ism', 'Login', 'Parol', 'Guruh']
            if not all(col in df.columns for col in required_columns):
                return JsonResponse({
                    'error': f'Missing required columns. Required: {required_columns}'
                }, status=400)
            
            created_count = 0
            error_count = 0
            
            with transaction.atomic():
                for index, row in df.iterrows():
                    try:
                        # Get or create group
                        group, _ = Group.objects.get_or_create(name=str(row['Guruh']))
                        
                        # Create user
                        user = CustomUser.objects.create_user(
                            username=str(row['Login']),
                            password=str(row['Parol']),
                            first_name=str(row['Ism']),
                            role='student'
                        )
                        
                        # Create student profile
                        Student.objects.get_or_create(
                            user=user,
                            defaults={'group': group}
                        )
                        
                        created_count += 1
                    except Exception:
                        error_count += 1
                        continue  # Continue with next row
            
            return JsonResponse({
                'success': True,
                'message': f'Imported {created_count} students, {error_count} errors'
            })
            
        except Exception as e:
            return JsonResponse({
                'error': f'Error processing file: {str(e)}'
            }, status=400)
    
    return JsonResponse({'error': 'No file provided'}, status=400)


# Results export (admin only)
@staff_member_required
def export_results(request):
    if request.user.role != 'admin':
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    results = StudentResult.objects.select_related(
        'student', 'exam', 'exam__subject'
    ).all()
    
    data = []
    for result in results:
        data.append({
            'student_username': result.student.username,
            'student_full_name': result.student.get_full_name(),
            'exam_title': result.exam.title,
            'exam_subject': result.exam.subject.name,
            'score': result.score,
            'total_questions': result.total_questions,
            'correct_answers': result.correct_answers,
            'attempt_number': result.attempt_number,
            'started_at': result.started_at.isoformat(),
            'completed_at': result.completed_at.isoformat() if result.completed_at else None
        })
    
    df = pd.DataFrame(data)
    
    # Create Excel response
    from io import BytesIO
    from django.http import HttpResponse
    from openpyxl import Workbook
    
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Results')
    
    output.seek(0)
    
    response = HttpResponse(
        output.read(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=exam_results.xlsx'
    
    return response
