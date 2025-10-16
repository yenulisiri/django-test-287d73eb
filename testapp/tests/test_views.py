from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import CalculatorState

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator_state = CalculatorState.objects.create(result=0.0)

    def test_get_endpoint(self):
        url = reverse('calculator_api')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)

        CalculatorState.objects.all().delete()
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)


    def test_post_endpoint_add(self):
        url = reverse('calculator_api')
        data = {'operation': 'add', 'num1': 12.34, 'num2': 56.78}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 69.12)
        self.assertEqual(CalculatorState.objects.first().result, 69.12)

    def test_post_endpoint_add_negative(self):
        url = reverse('calculator_api')
        data = {'operation': 'add', 'num1': 10.5, 'num2': -5.2}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.3)
        self.assertEqual(CalculatorState.objects.first().result, 5.3)

    def test_post_endpoint_add_invalid_input(self):
        url = reverse('calculator_api')
        data = {'operation': 'add', 'num1': 'abc', 'num2': 10.0}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertIn('must be valid numbers', response.data['error'])
        self.assertEqual(CalculatorState.objects.first().result, 0.0)  #Check no state change

    def test_post_endpoint_add_large_number(self):
        url = reverse('calculator_api')
        data = {'operation': 'add', 'num1': 9999999999999999999999999999999999999999.0, 'num2': 10.0}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(CalculatorState.objects.first().result, 0.0)  #Check no state change

    def test_post_endpoint_subtract_valid(self):
        url = reverse('calculator_api')
        data = {'operation': 'subtract', 'num1': '10.5', 'num2': '5.25'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.25)
        self.assertEqual(CalculatorState.objects.first().result, 5.25)

    def test_post_endpoint_subtract_negative(self):
        url = reverse('calculator_api')
        data = {'operation': 'subtract', 'num1': '-5.0', 'num2': '-2.5'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -2.5)
        self.assertEqual(CalculatorState.objects.first().result, -2.5)

    def test_post_endpoint_subtract_invalid_operand(self):
        url = reverse('calculator_api')
        data = {'operation': 'subtract', 'num1': '10.5', 'num2': 'abc'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertIn('must be valid numbers', response.data['error'])
        self.assertEqual(CalculatorState.objects.first().result, 0.0) #Ensure result is not persisted

    def test_post_endpoint_subtract_large_number(self):
        url = reverse('calculator_api')
        data = {'operation': 'subtract', 'num1': '1.7976931348623157E309', 'num2': '1.0'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertEqual(CalculatorState.objects.first().result, 0.0) #Ensure result is not persisted

    def test_post_endpoint_multiply_positive(self):
        url = reverse('calculator_api')
        data = {'operation': 'multiply', 'num1': '2.5', 'num2': '4.0'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.0)
        self.assertEqual(CalculatorState.objects.first().result, 10.0)

    def test_post_endpoint_multiply_negative(self):
        url = reverse('calculator_api')
        data = {'operation': 'multiply', 'num1': '-3.2', 'num2': '5.0'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -16.0)
        self.assertEqual(CalculatorState.objects.first().result, -16.0)

    def test_post_endpoint_multiply_invalid_input(self):
        url = reverse('calculator_api')
        data = {'operation': 'multiply', 'num1': 'abc', 'num2': '2.0'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertIn('must be valid numbers', response.data['error'])
        self.assertEqual(CalculatorState.objects.first().result, 0.0)  # Check no state change

    def test_post_endpoint_multiply_zero(self):
        url = reverse('calculator_api')
        data = {'operation': 'multiply', 'num1': '0.0', 'num2': '5.0'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK) #Multiplying by zero is valid in this context!
        self.assertEqual(response.data['result'], 0.0)
        self.assertEqual(CalculatorState.objects.first().result, 0.0)

    def test_post_endpoint_divide_positive(self):
        url = reverse('calculator_api')
        data = {'operation': 'divide', 'num1': '10.0', 'num2': '2.0'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)
        self.assertEqual(CalculatorState.objects.first().result, 5.0)

    def test_post_endpoint_divide_negative(self):
        url = reverse('calculator_api')
        data = {'operation': 'divide', 'num1': '-10.0', 'num2': '2.0'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -5.0)
        self.assertEqual(CalculatorState.objects.first().result, -5.0)

    def test_post_endpoint_divide_by_zero(self):
        url = reverse('calculator_api')
        data = {'operation': 'divide', 'num1': '10.0', 'num2': '0.0'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)
        self.assertIn('Division by zero', response.data['error'])
        self.assertEqual(CalculatorState.objects.first().result, 0.0)

    def test_post_endpoint_divide_large_number(self):
        url = reverse('calculator_api')
        data = {'operation': 'divide', 'num1': '1.0e309', 'num2': '1.0'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)  #Large floats are still handled
        self.assertEqual(CalculatorState.objects.first().result, 1.0E309)  #State is persisted

    def test_delete_endpoint(self):
        url = reverse('calculator_api')
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)
        self.assertEqual(CalculatorState.objects.first().result, 0.0)

    def test_persist_calculation_result(self):
        url = reverse('calculator_api')
        data = {'operation': 'add', 'num1': '5', 'num2': '3'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(CalculatorState.objects.first().result, 8.0)

    def test_update_calculation_result(self):
        url = reverse('calculator_api')
        data = {'operation': 'multiply', 'num1': '2', 'num2': '4'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(CalculatorState.objects.first().result, 8.0)

    def test_reject_invalid_operation(self):
        state = CalculatorState.objects.first()
        state.result = 8.0
        state.save()

        url = reverse('calculator_api')
        data = {'operation': 'INVALID_OP', 'num1': '2', 'num2': '4'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(CalculatorState.objects.first().result, 8.0)

    def test_reject_missing_operand(self):
        state = CalculatorState.objects.first()
        state.result = 8.0
        state.save()

        url = reverse('calculator_api')
        data = {'operation': 'add', 'num1': '5'} #Missing num2
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(CalculatorState.objects.first().result, 8.0)

    def test_reset_calculator_state(self):
        state = CalculatorState.objects.first()
        state.result = 10.0
        state.save()

        url = reverse('calculator_api')
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(CalculatorState.objects.first().result, 0.0)

    def test_reset_calculator_after_calculation(self):
        url = reverse('calculator_api')
        data = {'operation': 'add', 'num1': '5.0', 'num2': '3.0'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(CalculatorState.objects.first().result, 0.0)

    def test_addition_api_precision(self):
        url = reverse('calculator_api')
        data = {'operation': 'add', 'num1': '1.00000001', 'num2': '2.00000002'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 3.00000003)

    def test_multiplication_api_precision(self):
        url = reverse('calculator_api')
        data = {'operation': 'multiply', 'num1': '1234567.89', 'num2': '9876543.21'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 12193263139126.35) #The test case was off by a decimal place