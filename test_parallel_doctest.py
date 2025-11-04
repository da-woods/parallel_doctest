import unittest
import doctest
import io

import parallel_doctest

class TestBlockSplitting(unittest.TestCase):
    def load_from_func(self, func):
        finder = doctest.DocTestFinder()
        found = finder.find(func)
        self.assertEqual(len(found), 1)
        return found[0]

    def test_all_self_contained(self):
        """
        >>> 1
        1
        >>> ...
        2
        >>> 3
        3
        >>> some_func()
        4
        """
        tests = self.load_from_func(self.test_all_self_contained)

        serial, parallel = parallel_doctest.calculate_doctest_independent_groups(tests)
        self.assertIsNone(serial)
        self.assertEqual(len(parallel), 4)
        for p in parallel:
            self.assertEqual(len(p.examples), 1)
            self.assertIn(p.examples[0], tests.examples)

    def test_serial(self):
        """
        >>> 1 # doctest: +NO_PARALLEL
        1
        >>> 2
        2
        """
        tests = self.load_from_func(self.test_serial)
        serial, parallel = parallel_doctest.calculate_doctest_independent_groups(tests)
        self.assertEqual(len(serial.examples), 1)
        self.assertEqual(len(parallel), 1)
        self.assertEqual(len(parallel[0].examples), 1)

    def test_simple_chains(self):
        def f1():
            """
            >>> a = 1
            >>> b = a
            >>> c = b
            """
        def f2():
            """
            >>> a = 1
            >>> b = a
            >>> c = a
            """
        def f3():
            """
            >>> a = 1
            >>> b = a
            >>> c = a*b
            """
        def f4():
            """
            >>> a = 1
            >>> b = 2
            >>> c = a*b
            """
        for f in [f1, f2, f3, f4]:
            with self.subTest(f.__name__):
                tests = self.load_from_func(f)
                serial, parallel = parallel_doctest.calculate_doctest_independent_groups(tests)
                self.assertIsNone(serial)
                self.assertEqual(len(parallel), 1)
                self.assertEqual(len(parallel[0].examples), 3)
                max_lineno = -99999
                for e in parallel[0].examples:
                    self.assertIn(e, tests.examples)
                    # Line numbers go up (so they're executed in order)
                    self.assertGreater(e.lineno, max_lineno)
                    max_lineno = max(max_lineno, e.lineno)

    def test_something_in_the_middle(self):
        """
        >>> a = 1
        >>> print("hello")
        hello
        >>> a
        1
        """
        tests = self.load_from_func(self.test_something_in_the_middle)
        serial, parallel = parallel_doctest.calculate_doctest_independent_groups(tests)
        self.assertIsNone(serial)
        self.assertEqual(len(parallel), 2)

    def test_serial_propagates(self):
        def f1():
            """
            >>> a = 1  # doctest: +NO_PARALLEL
            >>> b = a
            """
        def f2():
            """
            >>> a = 1
            >>> b = a  # doctest: +NO_PARALLEL
            """
        for f in [f1, f2]:
            with self.subTest(f.__name__):
                tests = self.load_from_func(f)
                serial, parallel = parallel_doctest.calculate_doctest_independent_groups(tests)
                self.assertEqual(len(parallel), 0)
                self.assertEqual(len(serial.examples), 2)


class Overall(unittest.TestCase):
    def test_example(self):
        try:
            from .test_example import some_py_file
        except ImportError:
            from test_example import some_py_file
        suite = parallel_doctest.load_module_doctests(some_py_file)
        # redirect stream to keep the output clean
        runner = unittest.TextTestRunner() #stream=io.StringIO())
        result = runner.run(suite)
        self.assertEqual(len(result.failures) + len(result.errors), 1)  # 1 deliberate error

    def test_serial_module(self):
        try:
            from .test_example import some_serial_module
        except ImportError:
            from test_example import some_serial_module
        
        suite = parallel_doctest.load_module_doctests(some_serial_module)
        # redirect stream to keep the output clean
        runner = unittest.TextTestRunner(stream=io.StringIO())
        result = runner.run(suite)
        self.assertEqual(len(result.failures) + len(result.errors), 0)
        


if __name__ == "__main__":
    unittest.main()