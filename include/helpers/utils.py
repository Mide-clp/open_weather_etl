import time
import logging
import requests
from typing import Dict, Any, Optional, Callable

logger = logging.getLogger("airflow.task")


def retry_request(
    session_method: Callable,
    endpoint: str,
    params: Optional[Dict] = None,
    headers: Optional[Dict] = None,
    json_data: Optional[Dict] = None,
    max_retries: int = 5,
    base_delay: int = 2,  # Starting delay in seconds
) -> requests.Response:
    """
    Retry wrapper with Exponential Backoff.
    """
    # 429 (too many requests), 5xx (server errors)
    retry_codes = {429, 500, 502, 503, 504}

    for i in range(max_retries):
        try:
            if params is not None:
                response = session_method(endpoint, params=params, headers=headers)

            # If successful or a non-retryable error (like 401 Unauthorized), return it
            if response.status_code not in retry_codes:
                return response

            logger.warning(
                f"Retrying due to status {response.status_code} on {endpoint}. Attempt {i+1}/{max_retries}"
            )

        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout) as e:
            logger.warning(
                f"Retrying due to network error: {e}. Attempt {i+1}/{max_retries}"
            )

        # Exponential Backoff delay
        # 4s, 8s, 16s, 32s, 64s
        delay = base_delay * (2**i)
        time.sleep(delay)

    # If we get here, all retries failed
    raise Exception(f"Max retries exceeded for {endpoint}")
