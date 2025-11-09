from .parallel_doctest import testmod

import sys
m = __import__(sys.argv[1])
testmod(m)