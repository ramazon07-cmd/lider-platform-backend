from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.geography.models import District
from .models import User


class UserSerializer(serializers.ModelSerializer):
    region_name = serializers.CharField(source='region.name', read_only=True)
    district_name = serializers.CharField(source='district.name', read_only=True)
    class Meta:
        model = User
        fields = (
            'id', 'email', 'first_name', 'last_name', 'phone', 'birth_date',
            'avatar', 'region', 'district', 'role', 'total_points', 'date_joined', 'region_name', 'district_name'
        )
        read_only_fields = ('id', 'role', 'total_points', 'date_joined')

    def validate(self, attrs):
        region = attrs.get('region', getattr(self.instance, 'region', None))
        district = attrs.get('district', getattr(self.instance, 'district', None))
        if district and region and district.region_id != region.id:
            raise serializers.ValidationError({'district': 'Tuman tanlangan viloyatga tegishli emas.'})
        return attrs


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = (
            'email', 'password', 'password_confirm', 'first_name', 'last_name',
            'phone', 'birth_date', 'region', 'district'
        )

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password_confirm'):
            raise serializers.ValidationError({'password_confirm': 'Parollar mos emas.'})
        district = attrs.get('district')
        region = attrs.get('region')
        if district and region and district.region_id != region.id:
            raise serializers.ValidationError({'district': 'Tuman tanlangan viloyatga tegishli emas.'})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password')
        return User.objects.create_user(password=password, **validated_data)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['email'] = user.email
        token['role'] = user.role
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserSerializer(self.user, context=self.context).data
        return data


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()
