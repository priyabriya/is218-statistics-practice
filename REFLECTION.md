\# Reflection



\## Successful request trace



When the user enters `adjust 3 offset=2 scale=4`, the CLI passes the text to `prepare\_command`. The parser separates the operation name, value, and named settings. The factory normalizes the operation name, selects `Operations.adjust`, checks that `offset` and `scale` are allowed, and converts the inputs to numbers.



The factory creates a `Calculation` containing the value `3.0`, the selected operation, and the options `offset=2.0` and `scale=4.0`. Creating the `Calculation` does not perform the adjustment. `CalculateCommand.execute` later asks the session to calculate it. The calculation calls the static `Operations.adjust` method, which adds first and then scales: `(3 + 2) \* 4 = 20`. The session saves the calculation and its successful result, and the command displays `Result: 20.0000`.



\## Failed request trace



Assume the session already has a successful result in its history. For `span 1`, the parser and factory create a `Calculation` with one reading. The factory allows this because `span` accepts a variable number of readings; the minimum count is checked when the calculation executes.



`CalculateCommand` calls the session, which asks the calculation for its result. `Operations.span` detects that there is fewer than two readings and raises `ValueError`. Since the session records a result only after calculation succeeds, this failure does not change history. The error reaches the CLI, which displays an error and continues accepting requests. A following `last` request formats the previous successful result from history; it does not rerun that calculation.



\## Component responsibilities



The methods in `Operations` are static because they perform calculations without keeping session state. Command objects are instances because they hold the session and, for a calculation command, the calculation to execute. In the factory, `\*values` receives positional readings and `\*\*options` receives named settings such as `offset` and `scale`.



The factory selects an operation, validates its inputs and options, and creates a deferred `Calculation`. `CalculateCommand` executes that calculation through the session. `LastCommand` reads the saved calculation and result from history, so displaying the last result does not execute the operation again.



\## Error handling and attribution



`Operations.span` uses a look-before-you-leap check: it checks the number of readings before calling `min` and `max`. This lets the program raise a clear domain error when fewer than two readings are provided, instead of exposing a lower-level error from those functions.



I used the supplied starter as the base. Its calculation, validation, history, parser, command, and CSV components provided the existing structure. I adapted the operations and factory for `adjust` and `span`, added the `last` behavior and CSV span route, and corrected the session so it records only successful results. I did not reuse code from another project.



\## Student test rationale



\- `test\_student\_adjust\_applies\_offset\_before\_scale` uses a value, offset, and scale for which reversing the operation order produces a different result. It catches an implementation that scales before adding the offset.

\- `test\_student\_adjust\_zero\_scale\_with\_offset` checks the zero-scale boundary with a nonzero offset. It catches an implementation that adds the offset after scaling.

\- `test\_student\_span\_handles\_unsorted\_duplicate\_readings` uses negative, unsorted, and duplicate readings. It checks that span is based on the maximum minus the minimum, not on input order or the first and last items.

\- `test\_student\_span\_rejects\_named\_options` checks that `span` rejects named options. It catches a factory policy that accepts settings the operation does not support.

\- `test\_student\_last\_reuses\_saved\_result` uses a calculation whose result would change if it ran again. It checks that repeated `last` requests display the saved result without executing the calculation again.

