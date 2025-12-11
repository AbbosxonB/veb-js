from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db import transaction
from django.db.models import Count
from openpyxl import load_workbook
from io import BytesIO
from .models import Exam, Question, Answer
from .serializers import ExamSerializer, ExamCreateSerializer, ExamDetailSerializer, QuestionImportSerializer
from exam_system.users.models import SubjectGroup


@api_view(['GET'])
def get_exams(request):
    """Get exams based on user role"""
    if request.user.is_admin:
        exams = Exam.objects.all()
    elif request.user.is_teacher:
        exams = Exam.objects.filter(teacher=request.user)
    else:  # student
        # Students can only see exams for their group and subjects
        if not request.user.group:
            exams = Exam.objects.none()
        else:
            # Get subjects accessible to student's group
            subject_ids = SubjectGroup.objects.filter(
                group=request.user.group
            ).values_list('subject_id', flat=True)
            exams = Exam.objects.filter(
                subject_id__in=subject_ids,
                status='open'
            ).annotate(
                questions_count=Count('questions')
            ).filter(questions_count__gt=0)  # Only exams with questions
    
    # Apply filters
    subject_id = request.query_params.get('subject_id', None)
    if subject_id:
        exams = exams.filter(subject_id=subject_id)
    
    serializer = ExamSerializer(exams, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def get_exam_detail(request, exam_id):
    """Get detailed information about an exam"""
    try:
        exam = Exam.objects.get(id=exam_id)
        
        # Check permissions
        if request.user.is_admin:
            pass  # Admin can access any exam
        elif request.user.is_teacher:
            if exam.teacher != request.user:
                return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        else:  # student
            # Students can only access exams for their group and subjects
            if not request.user.group:
                return Response({'error': 'You are not assigned to any group'}, status=status.HTTP_403_FORBIDDEN)
            
            subject_group_exists = SubjectGroup.objects.filter(
                group=request.user.group,
                subject=exam.subject
            ).exists()
            
            if not subject_group_exists:
                return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = ExamDetailSerializer(exam)
        return Response(serializer.data)
        
    except Exam.DoesNotExist:
        return Response({'error': 'Exam not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def create_exam(request):
    """Create a new exam"""
    if not (request.user.is_admin or request.user.is_teacher):
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    data = request.data.copy()
    data['teacher'] = request.user.id  # Set the teacher to current user
    
    serializer = ExamCreateSerializer(data=data)
    if serializer.is_valid():
        exam = serializer.save()
        exam.teacher = request.user
        exam.save()
        return Response(ExamDetailSerializer(exam).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT', 'PATCH'])
def update_exam(request, exam_id):
    """Update an existing exam"""
    try:
        exam = Exam.objects.get(id=exam_id)
        
        # Only admin or the teacher who created the exam can update it
        if not (request.user.is_admin or (request.user.is_teacher and exam.teacher == request.user)):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        serializer = ExamCreateSerializer(exam, data=request.data, partial=request.method == 'PATCH')
        if serializer.is_valid():
            serializer.save()
            return Response(ExamDetailSerializer(exam).data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
    except Exam.DoesNotExist:
        return Response({'error': 'Exam not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['DELETE'])
def delete_exam(request, exam_id):
    """Delete an exam"""
    try:
        exam = Exam.objects.get(id=exam_id)
        
        # Only admin or the teacher who created the exam can delete it
        if not (request.user.is_admin or (request.user.is_teacher and exam.teacher == request.user)):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        exam.delete()
        return Response({'message': 'Exam deleted successfully'})
        
    except Exam.DoesNotExist:
        return Response({'error': 'Exam not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def import_questions_excel(request, exam_id):
    """Import questions from Excel file for an exam"""
    try:
        exam = Exam.objects.get(id=exam_id)
        
        # Only admin or the teacher who created the exam can import questions
        if not (request.user.is_admin or (request.user.is_teacher and exam.teacher == request.user)):
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        if 'file' not in request.FILES:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        file = request.FILES['file']
        
        # Check if file is Excel
        if not file.name.endswith(('.xlsx', '.xls')):
            return Response({'error': 'Only Excel files are allowed'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            wb = load_workbook(filename=BytesIO(file.read()))
            ws = wb.active
            
            imported_count = 0
            errors = []
            
            with transaction.atomic():
                for row_idx, row in enumerate(ws.iter_rows(min_row=2), start=2):  # Skip header row
                    if len(row) < 6:  # Need at least 6 columns: Question, A, B, C, D, Correct
                        errors.append(f'Row {row_idx}: Insufficient data')
                        continue
                    
                    try:
                        # Extract data from Excel row
                        question_text = str(row[0].value or '')
                        option_a = str(row[1].value or '')
                        option_b = str(row[2].value or '')
                        option_c = str(row[3].value or '')
                        option_d = str(row[4].value or '')
                        correct_option = str(row[5].value or '').upper()
                        
                        if not question_text:
                            errors.append(f'Row {row_idx}: Question text is required')
                            continue
                        
                        if correct_option not in ['A', 'B', 'C', 'D']:
                            errors.append(f'Row {row_idx}: Invalid correct option (must be A, B, C, or D)')
                            continue
                        
                        # Validate that we have all options
                        if not all([option_a, option_b, option_c, option_d]):
                            errors.append(f'Row {row_idx}: All four options (A, B, C, D) are required')
                            continue
                        
                        # Create question
                        question = Question.objects.create(
                            exam=exam,
                            text=question_text,
                            points=exam.points_per_question
                        )
                        
                        # Create answers
                        options = {
                            'A': option_a,
                            'B': option_b,
                            'C': option_c,
                            'D': option_d
                        }
                        
                        for opt_key, opt_value in options.items():
                            Answer.objects.create(
                                question=question,
                                text=opt_value,
                                is_correct=(opt_key == correct_option)
                            )
                        
                        imported_count += 1
                        
                    except Exception as e:
                        errors.append(f'Row {row_idx}: Error importing - {str(e)}')
            
            return Response({
                'imported_count': imported_count,
                'errors': errors
            })
            
        except Exception as e:
            return Response({'error': f'Error processing Excel file: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)
    
    except Exam.DoesNotExist:
        return Response({'error': 'Exam not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def get_exam_for_student(request, exam_id):
    """Get exam data for a student to take the exam"""
    try:
        exam = Exam.objects.prefetch_related('questions__answers').get(id=exam_id)
        
        # Check if exam is active and accessible to student
        if not exam.is_active:
            return Response({'error': 'Exam is not currently active'}, status=status.HTTP_403_FORBIDDEN)
        
        # Check if student belongs to a group that has access to this exam
        if not request.user.group:
            return Response({'error': 'You are not assigned to any group'}, status=status.HTTP_403_FORBIDDEN)
        
        subject_group_exists = SubjectGroup.objects.filter(
            group=request.user.group,
            subject=exam.subject
        ).exists()
        
        if not subject_group_exists:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Check if student has already taken this exam
        from exam_system.results.models import StudentResult
        has_taken = StudentResult.objects.filter(
            student=request.user,
            exam=exam
        ).exists()
        
        if has_taken:
            return Response({'error': 'You have already taken this exam'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get questions and randomize them (take max 25 or all if less than 25)
        questions = list(exam.questions.prefetch_related('answers').all())
        
        # For demo purposes, we'll shuffle questions server side
        # In production, you might want to implement proper randomization
        import random
        random.shuffle(questions)
        selected_questions = questions[:min(25, len(questions))]
        
        # Prepare response data
        exam_data = {
            'id': exam.id,
            'name': exam.name,
            'duration_minutes': exam.duration_minutes,
            'total_questions': len(selected_questions),
            'questions': []
        }
        
        for q in selected_questions:
            # Randomize answer options
            answers = list(q.answers.all())
            random.shuffle(answers)
            
            question_data = {
                'id': q.id,
                'text': q.text,
                'points': float(q.points),
                'answers': [{'id': ans.id, 'text': ans.text} for ans in answers]
            }
            exam_data['questions'].append(question_data)
        
        return Response(exam_data)
        
    except Exam.DoesNotExist:
        return Response({'error': 'Exam not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def get_available_exams_for_student(request):
    """Get exams available for the current student"""
    if not request.user.is_student:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    if not request.user.group:
        return Response([], status=status.HTTP_200_OK)
    
    # Get subjects accessible to student's group
    subject_ids = SubjectGroup.objects.filter(
        group=request.user.group
    ).values_list('subject_id', flat=True)
    
    # Get active exams for those subjects
    exams = Exam.objects.filter(
        subject_id__in=subject_ids,
        status='open'
    ).annotate(
        questions_count=Count('questions')
    ).filter(questions_count__gt=0)  # Only exams with questions
    
    # Exclude exams that student has already taken
    from exam_system.results.models import StudentResult
    taken_exam_ids = StudentResult.objects.filter(
        student=request.user
    ).values_list('exam_id', flat=True)
    
    available_exams = exams.exclude(id__in=taken_exam_ids)
    
    serializer = ExamSerializer(available_exams, many=True)
    return Response(serializer.data)