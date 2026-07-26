import time
import random
from functools import wraps

def retry(max_retries=3, base_delay=2, retry_exceptions=(Exception,)):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)

                except retry_exceptions as e:
                    if attempt == max_retries - 1:
                        raise e

                    wait = base_delay * (2 ** attempt) + random.uniform(0, 1)
                    time.sleep(wait)

        return wrapper
    return decorator
