from rest_framework import serializers

from .models import StudentProfile, InternshipRequest


class StudentProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = StudentProfile
        fields = ['id', 'user', 'student_id', 'full_name', 'email', 'gpa', 'major']
        extra_kwargs = {
            'user': {'write_only': True, 'required': False},
            # remove auto unique validator so nested update can pass the same student_id;
            # the database unique constraint still enforces it.
            'student_id': {'validators': []},
        }

    def validate_gpa(self, value):
        if value < 2.00:
            raise serializers.ValidationError(
                "GPA must be at least 2.00 to apply for an internship."
            )
        return value


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = StudentProfileSerializer(required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.partial:
            self.fields['student'].partial = True

    class Meta:
        model = InternshipRequest
        fields = [
            'id',
            'student',
            'company_name',
            'position',
            'start_date',
            'end_date',
            'status',
            'created_at',
        ]
        read_only_fields = ['status', 'created_at']

    def validate(self, data):
        start_date = data.get('start_date')
        end_date = data.get('end_date')

        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError({
                "end_date": "End date must be strictly after the start date."
            })

        return data

    def create(self, validated_data):
        student_data = validated_data.pop('student', None)
        if not student_data:
            raise serializers.ValidationError({'student': 'This field is required.'})
        student_id = student_data.pop('student_id', None)
        if not student_id:
            raise serializers.ValidationError({'student': {'student_id': 'This field is required.'}})
        student = StudentProfile.objects.filter(student_id=student_id).first()
        if student:
            for attr, value in student_data.items():
                setattr(student, attr, value)
            student.save()
        else:
            if not student_data.get('user'):
                raise serializers.ValidationError(
                    {'student': {'user': 'This field is required when creating a new student profile.'}}
                )
            student = StudentProfile.objects.create(student_id=student_id, **student_data)
        return InternshipRequest.objects.create(student=student, **validated_data)

    def update(self, instance, validated_data):
        student_data = validated_data.pop('student', None)
        if student_data:
            for attr, value in student_data.items():
                setattr(instance.student, attr, value)
            instance.student.save()
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance
