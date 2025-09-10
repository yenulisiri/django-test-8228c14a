from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer

class CalculatorAPIView(APIView):
    result = 0.0

    def get(self, request):
        """Retrieves the current calculation result."""
        return Response({'result': self.result}, status=status.HTTP_200_OK)

    def post(self, request):
        """Performs calculations."""
        operation = request.data.get('operation')
        num1 = request.data.get('num1')
        num2 = request.data.get('num2')

        if not all([operation, num1, num2]):
            return Response({'error': 'Missing parameters'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            num1 = float(num1)
            num2 = float(num2)
        except ValueError:
            return Response({'error': 'Invalid number format'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            if operation == 'add':
                self.result = num1 + num2
                op = '+'
            elif operation == 'subtract':
                self.result = num1 - num2
                op = '-'
            elif operation == 'multiply':
                self.result = num1 * num2
                op = '*'
            elif operation == 'divide':
                if num2 == 0:
                    return Response({'error': 'Division by zero'}, status=status.HTTP_400_BAD_REQUEST)
                self.result = num1 / num2
                op = '/'
            else:
                return Response({'error': 'Invalid operation'}, status=status.HTTP_400_BAD_REQUEST)

            calculation_data = {'num1': num1, 'num2': num2, 'operation': op, 'result': self.result}
            serializer = CalculationSerializer(data=calculation_data)
            if serializer.is_valid():
                serializer.save()

                return Response({
                    'message': f'{num1} {op} {num2} = {self.result}',
                    'result': self.result,
                    'calculation': serializer.data
                }, status=status.HTTP_200_OK)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def put(self, request):
        """Clears the calculator state (resets result to 0.0)."""
        self.result = 0.0
        return Response({'message': 'Calculator cleared', 'result': self.result}, status=status.HTTP_200_OK)