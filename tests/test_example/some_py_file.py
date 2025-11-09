import threading

def f():
    """
    >>> f()
    Hello
    """
    print("Hello")

def g(o):
    """
    >>> a = g(1)
    >>> print(a)
    1
    """
    return o

htid = None

def h():
    """
    >>> h()  # doctest: +NO_PARALLEL_BLOCK
    >>> h()
    >>> h()
    """
    global htid
    tid = threading.current_thread().native_id
    if htid is not None:
        assert htid == tid  # This is kind of a weak test that it isn't run in parallel
    htid = tid

__doc__ = """
>>> h()  # doctest: +NO_PARALLEL
"""

def should_fail():
    """
    >>> 1
    2
    """
    pass