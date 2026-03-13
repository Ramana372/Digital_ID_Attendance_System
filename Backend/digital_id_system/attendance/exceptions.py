"""
Custom Exception Handlers for the Attendance API
Provides consistent error responses across the application
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns structured error responses
    
    Args:
        exc: The exception instance
        context: Dictionary containing request context
    
    Returns:
        Response object with error details
    """
    
    # Call the default exception handler first
    response = exception_handler(exc, context)
    
    # If response exists, the exception was handled by DRF
    if response is not None:
        # Add additional context to error response
        custom_response_data = {
            'success': False,
            'error': {
                'type': exc.__class__.__name__,
                'message': str(exc),
                'status_code': response.status_code,
            }
        }
        
        # Include detailed errors if available
        if hasattr(response, 'data') and isinstance(response.data, dict):
            custom_response_data['error']['details'] = response.data
        
        response.data = custom_response_data
        return response
    
    # Handle unhandled exceptions
    logger.exception(f"Unhandled exception in {context['view']}: {exc}")
    
    error_response = {
        'success': False,
        'error': {
            'type': 'InternalServerError',
            'message': 'An unexpected error occurred. Please contact support.',
            'status_code': status.HTTP_500_INTERNAL_SERVER_ERROR,
        }
    }
    
    return Response(error_response, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
