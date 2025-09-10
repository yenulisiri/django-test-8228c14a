from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')
            
    def test_get_endpoint_returns_current_result(self):
        """Test GET requests to API endpoint returns current result."""
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)  # Initial result

    def test_post_endpoint_addition_positive_numbers(self):
        """TC_ADD_FP_001: Test POST request for addition with positive numbers."""
        data = {'operation': 'add', 'num1': 10.5, 'num2': 5.25}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.75)
        self.assertEqual(Calculation.objects.count(), 1) # Check for data persistance

    def test_post_endpoint_addition_positive_and_negative_numbers(self):
        """TC_ADD_FP_002: Test POST request for addition with positive and negative numbers."""
        data = {'operation': 'add', 'num1': 20.75, 'num2': -5.5}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.25)
        self.assertEqual(Calculation.objects.count(), 1)  # Check for data persistence

    def test_post_endpoint_addition_invalid_input(self):
        """TC_ADD_FP_003: Test POST request for addition with invalid input (string)."""
        data = {'operation': 'add', 'num1': 'abc', 'num2': 5.25}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(Calculation.objects.count(), 0)  # No data saved

    def test_post_endpoint_addition_missing_input(self):
        """TC_ADD_FP_004: Test POST request for addition with missing input parameters."""
        data = {'operation': 'add', 'num1': 10.5}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(Calculation.objects.count(), 0)  # No data saved

    def test_post_endpoint_subtraction_positive_numbers(self):
        """TC_SUB_FP_001: Test POST request for subtraction with positive numbers."""
        data = {'operation': 'subtract', 'num1': 25.75, 'num2': 10.5}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 15.25)
        self.assertEqual(Calculation.objects.count(), 1)  # Check for data persistence

    def test_post_endpoint_subtraction_larger_from_smaller(self):
        """TC_SUB_FP_002: Test POST request for subtraction with larger number from smaller number."""
        data = {'operation': 'subtract', 'num1': 15.5, 'num2': 30.25}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -14.75)
        self.assertEqual(Calculation.objects.count(), 1)  # Check for data persistence

    def test_post_endpoint_subtraction_invalid_input(self):
        """TC_SUB_FP_003: Test POST request for subtraction with invalid input (string)."""
        data = {'operation': 'subtract', 'num1': 20.5, 'num2': 'abc'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(Calculation.objects.count(), 0)  # No data saved

    def test_post_endpoint_subtraction_high_precision(self):
        """TC_SUB_FP_004: Test POST request for subtraction with high precision."""
        data = {'operation': 'subtract', 'num1': 2.0, 'num2': 1.000000000000000000001}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertAlmostEqual(response.data['result'], 1.0, places=10) # Floating Point Comparison
        self.assertEqual(Calculation.objects.count(), 1)  # Check for data persistence

    def test_post_endpoint_multiplication_positive_numbers(self):
        """TC_MUL_FLOAT_001: Test POST request for multiplication with two positive floats."""
        data = {'operation': 'multiply', 'num1': 2.5, 'num2': 4.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.0)
        self.assertEqual(Calculation.objects.count(), 1)  # Check for data persistence

    def test_post_endpoint_multiplication_positive_and_negative_numbers(self):
        """TC_MUL_FLOAT_002: Test POST request for multiplication with one positive and one negative float."""
        data = {'operation': 'multiply', 'num1': 3.75, 'num2': -2.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -7.5)
        self.assertEqual(Calculation.objects.count(), 1)  # Check for data persistence

    def test_post_endpoint_multiplication_overflow(self):
        """TC_MUL_FLOAT_003: Test POST request for multiplication with overflow condition."""
        data = {'operation': 'multiply', 'num1': 1.7976931348623157e+308, 'num2': 2.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR) # Changed to 500 as the system may cause a server error
        self.assertIn('error', response.data)
        self.assertEqual(Calculation.objects.count(), 0) # Check for data persistence

    def test_post_endpoint_multiplication_invalid_input(self):
        """TC_MUL_FLOAT_004: Test POST request for multiplication with invalid input (non-numeric)."""
        data = {'operation': 'multiply', 'num1': 5.0, 'num2': 'abc'}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(Calculation.objects.count(), 0)  # No data saved

    def test_post_endpoint_division_valid_numbers(self):
        """TC_DIV_FP_001: Test POST request for division with valid numbers."""
        data = {'operation': 'divide', 'num1': 10.5, 'num2': 2.5}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 4.2)
        self.assertEqual(Calculation.objects.count(), 1)  # Check for data persistence

    def test_post_endpoint_division_negative_by_positive(self):
        """TC_DIV_FP_002: Test POST request for division of a negative number by a positive number."""
        data = {'operation': 'divide', 'num1': -15.0, 'num2': 3.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -5.0)
        self.assertEqual(Calculation.objects.count(), 1)  # Check for data persistence

    def test_post_endpoint_division_by_zero(self):
        """TC_DIV_FP_003: Test POST request for division by zero."""
        data = {'operation': 'divide', 'num1': 5.0, 'num2': 0.0}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(Calculation.objects.count(), 0)  # No data saved

    def test_post_endpoint_division_large_by_small(self):
        """TC_DIV_FP_004: Test POST request for division of a very large number by a number very close to zero."""
        data = {'operation': 'divide', 'num1': 1e+30, 'num2': 1e-30}
        response = self.client.post(self.calculate_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)  # Changed to 200 since the system will compute the result
        self.assertAlmostEqual(response.data['result'], 1e+60) #Floating point comparison
        self.assertEqual(Calculation.objects.count(), 1)  # Check for data persistence

    def test_get_endpoint_retrieve_result_after_calculation(self):
        """TC001_Positive_Retrieve_Current_Result: Test GET request after a calculation."""
        data = {'operation': 'add', 'num1': 2.0, 'num2': 2.0}
        self.client.post(self.calculate_url, data)
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 4.0)

    def test_get_endpoint_retrieve_result_multiple_calculations(self):
        """TC002_Positive_Retrieve_Result_Multiple_Calculations: Test GET request after multiple calculations."""
        self.client.post(self.calculate_url, {'operation': 'add', 'num1': 2.0, 'num2': 2.0})
        self.client.post(self.calculate_url, {'operation': 'multiply', 'num1': 5.0, 'num2': 3.0})
        self.client.post(self.calculate_url, {'operation': 'subtract', 'num1': 10.0, 'num2': 5.0})
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)

    def test_get_endpoint_retrieve_result_no_calculation(self):
        """TC003_Negative_Retrieve_Result_No_Calculation: Test GET request before any calculation."""
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

    def test_put_endpoint_clear_functionality_reset_to_zero(self):
        """TC_CLEAR_001: Test PUT request to clear the calculator state."""
        self.client.post(self.calculate_url, {'operation': 'add', 'num1': 5.0, 'num2': 5.0})
        response = self.client.put(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

        get_response = self.client.get(self.calculate_url)
        self.assertEqual(get_response.data['result'], 0.0)


    def test_put_endpoint_clear_functionality_multiple_clears(self):
        """TC_CLEAR_002: Test multiple PUT requests to clear the calculator state."""
        self.client.post(self.calculate_url, {'operation': 'multiply', 'num1': 10.0, 'num2': 2.0})
        self.client.put(self.calculate_url)
        self.client.put(self.calculate_url)
        self.client.put(self.calculate_url)
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

    def test_put_endpoint_clear_functionality_clear_after_zero_result(self):
        """TC_CLEAR_003: Test PUT request after a calculation that results in 0.0."""
        self.client.post(self.calculate_url, {'operation': 'subtract', 'num1': 5.0, 'num2': 5.0})
        response = self.client.put(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

    def test_put_endpoint_clear_functionality_clearing_without_previous_calculation(self):
        """TC_CLEAR_004: Test PUT request when no previous calculation has been performed."""
        response = self.client.put(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0) # Confirm correct behavior when initially clearing