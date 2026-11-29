import functools
import logging
import time

logger = logging.getLogger("retry")


def retry(times: int = 2, on: tuple[type[Exception], ...] = (Exception,), delay: float = 1.0):
    """Run the decorated method again when it raises one of ``on``; ``times`` = attempts in total.

    Use it for a step that fails now and then for a reason outside the test (a slow page load),
    never to hide a wrong value: assertions are not retried unless AssertionError is in ``on``.
    """
    def decorator(method):
        @functools.wraps(method)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return method(*args, **kwargs)
                except on as error:
                    if attempt == times:
                        raise
                    logger.warning("%s failed (%s), attempt %d of %d", method.__name__,
                                   type(error).__name__, attempt + 1, times)
                    time.sleep(delay)
        return wrapper
    return decorator
