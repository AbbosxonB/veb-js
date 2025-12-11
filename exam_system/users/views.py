from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.contrib.auth import login
from django.db import transaction
from openpyxl import load_workbook
from io import BytesIO
import os
from .models import CustomUser, Group, SubjectGroup
from .serializers import UserSerializer, CreateUserSerializer, LoginSerializer, GroupSerializer, SubjectSerializer, SubjectGroupSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        login(request, user)
        return Response({
            'user': UserSerializer(user).data,
            'message': 'Login successful'
        })
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def get_user_profile(request):
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@api_view(['GET'])
def get_groups(request):
    groups = Group.objects.all()
    serializer = GroupSerializer(groups, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def get_subjects(request):
    if request.user.is_teacher:
        # Teachers can only see subjects they teach
        subjects = Subject.objects.filter(teacher=request.user)
    elif request.user.is_admin:
        # Admins can see all subjects
        subjects = Subject.objects.all()
    else:
        # Students can see subjects they have access to
        groups = [request.user.group] if request.user.group else []
        subject_ids = SubjectGroup.objects.filter(group__in=groups).values_list('subject_id', flat=True)
        subjects = Subject.objects.filter(id__in=subject_ids)
    
    serializer = SubjectSerializer(subjects, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def get_users(request):
    if not request.user.is_admin:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    role_filter = request.query_params.get('role', None)
    users = CustomUser.objects.all()
    
    if role_filter:
        users = users.filter(role=role_filter)
    
    serializer = UserSerializer(users, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def create_user(request):
    if not request.user.is_admin:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    serializer = CreateUserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PATCH'])
def update_user_status(request, user_id):
    if not request.user.is_admin:
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    try:
        user = CustomUser.objects.get(id=user_id)
        is_active = request.data.get('is_active', user.is_active)
        user.is_active = is_active
        user.save()
        return Response(UserSerializer(user).data)
    except CustomUser.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
def import_students_excel(request):
    if not request.user.is_admin:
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
                if len(row) < 4:  # Need at least 4 columns: name, username, password, group
                    errors.append(f'Row {row_idx}: Insufficient data')
                    continue
                
                try:
                    # Extract data from Excel row
                    name_parts = str(row[0].value or '').split(' ', 1)
                    first_name = name_parts[0] if name_parts else ''
                    last_name = name_parts[1] if len(name_parts) > 1 else ''
                    
                    username = str(row[1].value or '')
                    password = str(row[2].value or '')
                    group_name = str(row[3].value or '')
                    
                    if not username or not password:
                        errors.append(f'Row {row_idx}: Username or password missing')
                        continue
                    
                    # Get or create group
                    group, created = Group.objects.get_or_create(name=group_name)
                    
                    # Create user
                    user = CustomUser.objects.create_user(
                        username=username,
                        first_name=first_name,
                        last_name=last_name,
                        password=password,
                        role='student',
                        group=group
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


@api_view(['GET'])
def get_subject_groups(request):
    """Get subject-group relationships"""
    if request.user.is_admin:
        subject_groups = SubjectGroup.objects.all()
    elif request.user.is_teacher:
        subject_groups = SubjectGroup.objects.filter(subject__teacher=request.user)
    else:  # student
        if request.user.group:
            subject_groups = SubjectGroup.objects.filter(group=request.user.group)
        else:
            subject_groups = SubjectGroup.objects.none()
    
    serializer = SubjectGroupSerializer(subject_groups, many=True)
    return Response(serializer.data)


@api_view(['POST'])
def create_subject_group(request):
    """Create a relationship between a subject and a group"""
    if not (request.user.is_admin or request.user.is_teacher):
        return Response({'error': 'Permission denied'}, status=status.HTTP_403_FORBIDDEN)
    
    subject_id = request.data.get('subject_id')
    group_id = request.data.get('group_id')
    
    if not subject_id or not group_id:
        return Response({'error': 'Both subject_id and group_id are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        from .models import Subject
        subject = Subject.objects.get(id=subject_id)
        
        # If user is teacher, ensure they own the subject
        if request.user.is_teacher and subject.teacher != request.user:
            return Response({'error': 'You can only assign your own subjects'}, status=status.HTTP_403_FORBIDDEN)
        
        group = Group.objects.get(id=group_id)
        
        subject_group, created = SubjectGroup.objects.get_or_create(
            subject=subject,
            group=group
        )
        
        serializer = SubjectGroupSerializer(subject_group)
        if created:
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.data)
            
    except Subject.DoesNotExist:
        return Response({'error': 'Subject not found'}, status=status.HTTP_404_NOT_FOUND)
    except Group.DoesNotExist:
        return Response({'error': 'Group not found'}, status=status.HTTP_404_NOT_FOUND)