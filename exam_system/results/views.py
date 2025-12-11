from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db import transaction
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from .models import StudentResult, Message
from .serializers import StudentResultSerializer, MessageSerializer
from exam_system.exams.models import Exam
from exam_system.users.models import CustomUser, SubjectGroup


@api_view(['GET'])
def get_results(request):
    """Get results based on user role"""
    if request.user.is_admin:
        results = StudentResult.objects.all()
    elif request.user.is_teacher:
        # Teachers can see results for exams they created
        results = StudentResult.objects.filter(exam__teacher=request.user)
    else:  # student
        # Students can only see their own results
        results = StudentResult.objects.filter(student=request.user)
    
    # Apply filters
    exam_id = request.query_params.get('exam_id', None)
    student_id = request.query_params.get('student_id', None)
    
    if exam_id:
        results = results.filter(exam_id=exam_id)
    if student_id and (request.user.is_admin or request.user.is_teacher):
        results = results.filter(student_id=student_id)
    
    serializer = StudentResultSerializer(results, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def submit_exam_answers(request, exam_id):
    """Submit exam answers and calculate score"""
    try:
        exam = Exam.objects.get(id=exam_id)
        
        # Check if student has access to this exam
        if not request.user.is_student:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        if not request.user.group:
            return Response({'error': 'You are not assigned to any group'}, status=status.HTTP_403_FORBIDDEN)
        
        subject_group_exists = SubjectGroup.objects.filter(
            group=request.user.group,
            subject=exam.subject
        ).exists()
        
        if not subject_group_exists:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        # Check if student has already taken this exam
        from .models import StudentResult
        existing_result = StudentResult.objects.filter(
            student=request.user,
            exam=exam
        ).first()
        
        if existing_result:
            return Response({'error': 'You have already taken this exam'}, status=status.HTTP_403_FORBIDDEN)
        
        # Get submitted answers
        answers = request.data.get('answers', [])
        time_spent = request.data.get('time_spent', 0)  # in seconds
        
        # Calculate score
        total_score = 0
        max_possible_score = 0
        
        for answer in answers:
            question_id = answer.get('question_id')
            selected_answer_id = answer.get('selected_answer_id')
            
            try:
                question = exam.questions.get(id=question_id)
                max_possible_score += float(question.points)
                
                # Find the selected answer
                selected_answer = question.answers.get(id=selected_answer_id)
                
                if selected_answer.is_correct:
                    total_score += float(question.points)
                    
            except Exception:
                # If there's an error with this question, skip it
                continue
        
        # Create result record
        result = StudentResult.objects.create(
            student=request.user,
            exam=exam,
            score=total_score,
            time_spent=time_spent,
            answers_json=answers  # Store the answers for review later
        )
        
        serializer = StudentResultSerializer(result)
        return Response({
            'result': serializer.data,
            'calculated_score': total_score,
            'max_possible_score': max_possible_score
        })
        
    except Exam.DoesNotExist:
        return Response({'error': 'Exam not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def export_results_excel(request):
    """Export results to Excel file"""
    if not request.user.is_admin:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    exam_id = request.query_params.get('exam_id', None)
    
    # Build queryset based on filters
    results = StudentResult.objects.select_related('student', 'exam', 'exam__subject').all()
    
    if exam_id:
        results = results.filter(exam_id=exam_id)
    
    # Create Excel workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Exam Results"
    
    # Add headers
    headers = ["Student Name", "Username", "Group", "Exam Name", "Subject", "Score", "Max Score", "Time Spent (sec)", "Attempt", "Date"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")
    
    # Add data rows
    for row_idx, result in enumerate(results, 2):
        student_name = f"{result.student.first_name} {result.student.last_name}".strip()
        if not student_name:
            student_name = result.student.username
        
        group_name = result.student.group.name if result.student.group else "N/A"
        time_spent = result.time_spent if result.time_spent else 0
        attempt_number = result.attempt_number if result.attempt_number else 1
        
        # Calculate max possible score for this exam
        max_score = sum(float(q.points) for q in result.exam.questions.all())
        
        data = [
            student_name,
            result.student.username,
            group_name,
            result.exam.name,
            result.exam.subject.name,
            float(result.score),
            max_score,
            time_spent,
            attempt_number,
            result.completed_at.strftime("%Y-%m-%d %H:%M:%S") if result.completed_at else ""
        ]
        
        for col, value in enumerate(data, 1):
            ws.cell(row=row_idx, column=col, value=value)
    
    # Auto-adjust column widths
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Save to response
    from io import BytesIO
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    
    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=exam_results.xlsx'
    return response


@api_view(['GET'])
def get_messages(request):
    """Get messages for the current user"""
    if request.user.is_student:
        # Students get messages for their group or all students
        if request.user.group:
            messages = Message.objects.filter(
                models.Q(all_students=True) | 
                models.Q(groups=request.user.group)
            ).order_by('-created_at')
        else:
            messages = Message.objects.filter(all_students=True).order_by('-created_at')
    elif request.user.is_teacher:
        # Teachers can see messages they sent
        messages = Message.objects.filter(sender=request.user).order_by('-created_at')
    else:  # admin
        # Admins can see all messages
        messages = Message.objects.all().order_by('-created_at')
    
    from django.db import models
    serializer = MessageSerializer(messages, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def send_message(request):
    """Send a message to students"""
    if not (request.user.is_admin or request.user.is_teacher):
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    title = request.data.get('title')
    content = request.data.get('content')
    message_type = request.data.get('message_type', 'announcement')
    group_ids = request.data.get('group_ids', [])
    all_students = request.data.get('all_students', False)
    
    if not title or not content:
        return Response({'error': 'Title and content are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    message = Message.objects.create(
        title=title,
        content=content,
        message_type=message_type,
        sender=request.user,
        all_students=all_students
    )
    
    if group_ids and not all_students:
        from exam_system.users.models import Group
        groups = Group.objects.filter(id__in=group_ids)
        message.groups.set(groups)
    
    serializer = MessageSerializer(message)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def reset_attempt(request, result_id):
    """Reset a student's exam attempt (for admin only)"""
    if not request.user.is_admin:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        result = StudentResult.objects.get(id=result_id)
        
        # Create a new attempt by incrementing the attempt number
        next_attempt = result.attempt_number + 1
        
        # We'll just update the attempt number to allow retake
        # In a real implementation, you might want to create a new record instead
        result.attempt_number = next_attempt
        result.score = 0  # Reset score
        result.time_spent = 0  # Reset time
        result.answers_json = None  # Clear answers
        result.save()
        
        serializer = StudentResultSerializer(result)
        return Response(serializer.data)
        
    except StudentResult.DoesNotExist:
        return Response({'error': 'Result not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET'])
def get_student_attempts(request, student_id, exam_id):
    """Get all attempts by a student for a specific exam"""
    if not (request.user.is_admin or request.user.is_teacher):
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        student = CustomUser.objects.get(id=student_id, role='student')
        exam = Exam.objects.get(id=exam_id)
        
        # Check if teacher has access to this exam
        if request.user.is_teacher and exam.teacher != request.user:
            return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
        
        results = StudentResult.objects.filter(
            student=student,
            exam=exam
        ).order_by('attempt_number')
        
        serializer = StudentResultSerializer(results, many=True)
        return Response(serializer.data)
        
    except CustomUser.DoesNotExist:
        return Response({'error': 'Student not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exam.DoesNotExist:
        return Response({'error': 'Exam not found'}, status=status.HTTP_404_NOT_FOUND)