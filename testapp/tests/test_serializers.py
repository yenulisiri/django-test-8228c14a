from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
            
    def test_calculation_serializer_valid_data(self):
        """Test serializer with valid data."""
        data = {
            'num1': 10.5,
            'num2': 5.25,
            'operation': '+',
            'result': 15.75
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        serializer.save()

        calculation = Calculation.objects.get(num1=10.5)
        self.assertEqual(calculation.num2, 5.25)

    def test_calculation_serializer_invalid_data(self):
        """Test serializer with invalid data."""
        data = {
            'num1': 'abc',  # Invalid data type
            'num2': 5.25,
            'operation': '+',
            'result': 15.75
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('num1', serializer.errors)

    def test_calculation_serializer_missing_data(self):
        """Test serializer with missing required fields."""
        data = {
            'num1': 10.5,
            'num2': 5.25,
            'result': 15.75, # Missing operation
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('operation', serializer.errors)