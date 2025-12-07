"""
Custom exception handlers for the API
"""

from rest_framework.views import exception_handler
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from django.core.exceptions import PermissionDenied
from django.http import Http404
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler to provide consistent error responses
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    if response is not None:
        # Customize the response data
        custom_response_data = {
            'success': False,
            'error': {
                'message': None,
                'details': {},
                'code': response.status_code
            }
        }

        # Handle different types of exceptions
        if isinstance(exc, ValidationError):
            custom_response_data['error']['message'] = 'Validation Error'
            custom_response_data['error']['details'] = response.data
        else:
            if isinstance(response.data, dict):
                custom_response_data['error']['message'] = response.data.get(
                    'detail',
                    str(exc)
                )
                custom_response_data['error']['details'] = response.data
            else:
                custom_response_data['error']['message'] = str(exc)

        response.data = custom_response_data

        # Log the exception
        logger.error(
            f"Exception: {exc.__class__.__name__} - {str(exc)}\n"
            f"Context: {context}"
        )

    else:
        # Handle non-DRF exceptions
        if isinstance(exc, Http404):
            return Response(
                {
                    'success': False,
                    'error': {
                        'message': 'Resource not found',
                        'code': 404
                    }
                },
                status=404
            )
        elif isinstance(exc, PermissionDenied):
            return Response(
                {
                    'success': False,
                    'error': {
                        'message': 'Permission denied',
                        'code': 403
                    }
                },
                status=403
            )
        else:
            # Log unexpected exceptions
            logger.exception(f"Unexpected exception: {exc}")
            return Response(
                {
                    'success': False,
                    'error': {
                        'message': 'Internal server error',
                        'code': 500
                    }
                },
                status=500
            )

    return response

