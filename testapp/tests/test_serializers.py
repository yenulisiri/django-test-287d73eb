from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import CalculatorState
from testapp.serializers import CalculatorStateSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator_state = CalculatorState.objects.create(result=5.0)
            
    def test_serializer_valid_data(self):
        serializer_data = {'result': 10.0}
        serializer = CalculatorStateSerializer(data=serializer_data)
        self.assertTrue(serializer.is_valid())
        state = serializer.save()
        self.assertEqual(state.result, 10.0)

    def test_serializer_read_only_fields(self):
        serializer_data = {'id': 99, 'result': 10.0}  # Attempt to set 'id'
        serializer = CalculatorStateSerializer(data=serializer_data)
        self.assertTrue(serializer.is_valid())  # Still valid; 'id' will be ignored

        state = serializer.save()
        self.assertNotEqual(state.id, 99) # Ensure 'id' was not set from serializer_data