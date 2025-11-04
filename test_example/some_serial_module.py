my_global = 0

def test_none():
    """
    This test is pretty pointless except it disables parallelness for the whole module

    >>> None  # doctest: +NO_PARALLEL_MODULE
    """

def test_write():
    """
    >>> for _ in range(2000):
    ...     test_write()
    """
    global my_global
    my_global += 1

def reset():
    global my_global
    my_global = 0

def test_read():
    """
    >>> reset()
    >>> for _ in range(2000):
    ...    test_read()
    """
    assert my_global == 0  # There's some chance this'll fail if parallelized
