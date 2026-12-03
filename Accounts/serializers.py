from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
#import password validation
from django.contrib.auth.password_validation import validate_password 
from  .models import User
class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True,validators=[validate_password])
    role= serializers.ChoiceField(read_only=True, choices=User.Role.choices, default=User.Role.USER)
    class Meta: 
        model = User
        fields = ['id', 'username', 'email', 'password', 'role', 'phone']
       

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = {
            'id': self.user.id,
            'username': self.user.username,
            'email': self.user.email,
            'role': self.user.role,
            'phone': self.user.phone,
        }
        return data