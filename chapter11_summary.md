
import unittest


# ==================================================
# 1. TESTING A FUNCTION
# ==================================================

# This function combines a first name, middle name
# (optional), and last name into a formatted full name.

def get_formatted_name(first, last, middle=''):

    if middle:
        full_name = first + ' ' + middle + ' ' + last
    else:
        full_name = first + ' ' + last

    return full_name.title()


# ==================================================
# 2. UNIT TESTS AND TEST CASES
# ==================================================

# We create a test case by inheriting from unittest.TestCase.
# Every method starting with test_ will run automatically.

class NamesTestCase(unittest.TestCase):

    # Test if a first name and last name work correctly.
    def test_first_last_name(self):

        formatted_name = get_formatted_name('janis', 'joplin')

        # assertEqual() checks whether two values are equal.
        self.assertEqual(formatted_name, 'Janis Joplin')

    # Test if a middle name is also formatted correctly.
    def test_first_last_middle_name(self):

        formatted_name = get_formatted_name(
            'wolfgang', 'mozart', 'amadeus'
        )

        self.assertEqual(
            formatted_name,
            'Wolfgang Amadeus Mozart'
        )


# ==================================================
# 3. DIFFERENT ASSERT METHODS
# ==================================================

# assertEqual(a, b) checks if a == b.
# assertNotEqual(a, b) checks if a != b.
# assertTrue(x) checks if x is True.
# assertFalse(x) checks if x is False.
# assertIn(item, list) checks if an item is in a list.
# assertNotIn(item, list) checks if an item is not in a list.

class AssertExamples(unittest.TestCase):

    def test_assert_methods(self):

        self.assertEqual(5, 5)
        self.assertNotEqual(5, 3)

        self.assertTrue(10 > 5)
        self.assertFalse(10 < 5)

        self.assertIn('Ali', ['Ali', 'Veli'])
        self.assertNotIn('Murad', ['Ali', 'Veli'])


# ==================================================
# 4. TESTING A CLASS
# ==================================================

# This class creates an anonymous survey.
# It stores a question and collects responses.

class AnonymousSurvey:

    def __init__(self, question):

        # Store the survey question.
        self.question = question

        # Create an empty list for responses.
        self.responses = []

    # Display the survey question.
    def show_question(self):
        print(self.question)

    # Add a new response to the list.
    def store_response(self, new_response):
        self.responses.append(new_response)

    # Display all stored responses.
    def show_results(self):
        print("Survey results:")

        for response in self.responses:
            print('- ' + response)


# ==================================================
# 5. TESTING THE ANONYMOUS SURVEY CLASS
# ==================================================

class TestAnonymousSurvey(unittest.TestCase):

    # setUp() runs before every test method.
    # It creates objects and attributes that can
    # be used in all test methods.

    def setUp(self):

        question = "What language did you first learn to speak?"

        # Create a survey object.
        self.my_survey = AnonymousSurvey(question)

        # Create a list of responses.
        self.responses = ['English', 'Spanish', 'Mandarin']

    # Test if one response is stored correctly.
    def test_store_single_response(self):

        self.my_survey.store_response(self.responses[0])

        # Check if the response is in the survey list.
        self.assertIn(
            self.responses[0],
            self.my_survey.responses
        )

    # Test if three responses are stored correctly.
    def test_store_three_responses(self):

        # Store all responses using a loop.
        for response in self.responses:
            self.my_survey.store_response(response)

        # Check if every response is in the survey list.
        for response in self.responses:
            self.assertIn(response, self.my_survey.responses)


# ==================================================
# 6. RUNNING THE TESTS
# ==================================================

# unittest.main() runs all discovered test methods.
# Python automatically finds methods starting with test_.

if __name__ == '__main__':
    unittest.main()
