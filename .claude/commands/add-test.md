Create a unit-test skeleton for a function or class in the current file.

Steps:

1. Ask the user (or infer from context) which function/class to test.
2. Identify the language and test framework already used in the project
   (e.g. xUnit for C#, pytest for Python).
3. Generate a test file next to the source file (or in the matching test
   project), following existing naming conventions.
4. Include:
   - One "happy path" test.
   - One edge-case / boundary test.
   - One failure / exception test (if applicable).
   - TODO comments where the user should fill in assertions.
5. Do NOT run the tests — just write the skeleton.
