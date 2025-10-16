from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import CalculatorState
from .serializers import CalculatorStateSerializer

class CalculatorAPIView(APIView):
    def get(self, request):
        """
        Get the current calculator state (result).
        """
        state = CalculatorState.objects.first()
        if not state:
            state = CalculatorState.objects.create()
        serializer = CalculatorStateSerializer(state)
        return Response(serializer.data)

    def post(self, request):
        """
        Perform a calculation.  Operation must be one of 'add', 'subtract', 'multiply', or 'divide'.
        Requires 'operation', 'num1', and 'num2' in the request data.
        """
        operation = request.data.get('operation')
        num1 = request.data.get('num1')
        num2 = request.data.get('num2')

        if not all([operation, num1, num2]):
            return Response({"error": "operation, num1, and num2 are required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            num1 = float(num1)
            num2 = float(num2)
        except ValueError:
            return Response({"error": "num1 and num2 must be valid numbers."}, status=status.HTTP_400_BAD_REQUEST)

        state = CalculatorState.objects.first()
        if not state:
            state = CalculatorState.objects.create()

        if operation == 'add':
            result = num1 + num2
        elif operation == 'subtract':
            result = num1 - num2
        elif operation == 'multiply':
            result = num1 * num2
        elif operation == 'divide':
            if num2 == 0:
                return Response({"error": "Division by zero is not allowed."}, status=status.HTTP_400_BAD_REQUEST)
            result = num1 / num2
        else:
            return Response({"error": "Invalid operation. Choose from 'add', 'subtract', 'multiply', 'divide'."}, status=status.HTTP_400_BAD_REQUEST)

        state.result = result
        state.save()
        serializer = CalculatorStateSerializer(state)

        return Response(serializer.data)

    def delete(self, request):
        """
        Clear the calculator (reset result to 0.0).
        """
        state = CalculatorState.objects.first()
        if not state:
            state = CalculatorState.objects.create()
        state.result = 0.0
        state.save()
        serializer = CalculatorStateSerializer(state)
        return Response(serializer.data)