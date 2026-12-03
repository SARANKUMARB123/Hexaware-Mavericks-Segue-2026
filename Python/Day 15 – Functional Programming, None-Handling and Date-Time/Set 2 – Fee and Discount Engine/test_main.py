
import unittest
from functools import reduce
from school_fee import (
    Student,
    early_bird,
    sibling,
    scholarship,
    discounts,
    original_function,
    refactored_function,
    sorted_students,
    discounted_fees,
    dispatch,
    wrong_functions,
    correct_functions
)


class TestSchoolFee(unittest.TestCase):

    def test_early_bird(self):
        self.assertEqual(early_bird(10000), 9000)

    def test_sibling(self):
        self.assertEqual(sibling(10000), 9500)

    def test_scholarship(self):
        self.assertEqual(scholarship(10000), 8000)

    def test_callable(self):
        self.assertTrue(callable(early_bird))

    def test_combined_discount(self):
        result = reduce(
            lambda amount, rule: rule(amount),
            discounts,
            10000
        )
        self.assertAlmostEqual(result, 6840)

    def test_discount_order(self):
        history = []

        def apply(amount, rule):
            history.append(rule.name)
            return rule(amount)

        reduce(apply, discounts, 10000)

        self.assertEqual(history, [
            "Early Bird",
            "Sibling",
            "Scholarship"
        ])

    def test_refactored_function(self):
        fees = [5000, 10000, 15000, 8000, 20000]

        self.assertEqual(
            original_function(fees),
            refactored_function(fees)
        )

    def test_empty_list(self):
        self.assertEqual(refactored_function([]), [])

    def test_below_threshold(self):
        self.assertEqual(refactored_function([5000]), [])

    def test_sorting(self):
        self.assertEqual(
            [student.name for student in sorted_students],
            ["Priya", "Kumar", "Arun"]
        )

    def test_map_discount(self):
        self.assertEqual(
            discounted_fees,
            [13500, 9000, 10800]
        )

    def test_installment(self):
        self.assertEqual(
            dispatch["installment"](10000), 5000
        )

    def test_constructor(self):
        student = dispatch["create_student"]("Ravi", 18000)
        self.assertIsInstance(student, Student)

    def test_late_binding(self):
        result = [func(10000) for func in wrong_functions]
        self.assertEqual(result, [8000, 8000, 8000])

    def test_fixed_late_binding(self):
        result = [func(10000) for func in correct_functions]
        self.assertEqual(result, [9000, 9500, 8000])


if __name__ == "__main__":
    unittest.main()
