# GROUP-5 - lab 3 - variant 3

This project implements an embedded domain-specific language (eDSL)
for a Mealy finite state machine (FSM).

The implementation allows users to describe computational processes
using a compact Python-based DSL. The system supports configurable
state transitions, execution tracing, validation, visualization,
and property-based testing.

The project includes a complex example of a traffic light controller
that models a physical system with timer-based events.

## Project structure

- `mealy.py` -- Mealy finite state machine implementation and examples.
- `test_mealy.py` -- Unit tests and property-based tests.

## Features

- Embedded DSL for Mealy finite state machines
- Immutable-like fluent transition definition
- Runtime state transition execution
- Computational process tracing
- Transition validation and error handling
- Logging of computational steps
- GraphViz DOT export
- Markdown table export
- Traffic light controller example
- Unit testing with `pytest`
- Property-based testing with `hypothesis`
- Generic typing support
- Reset and replay functionality

## Contribution

- Luo Mengyao – Core implementation: `MealyMachine` class, transition
  system, execution engine, trace recording, validation decorators,
  GraphViz export, Markdown export, traffic light example,
  logging support, and FSM runtime behavior.
- Du Huilin – Testing and documentation: unit tests, property-based
  tests, edge-case validation, `README.md`, project documentation,
  and GitHub Actions configuration.

## Changelog

- 27.05.2026 - 1
   - Update README. Add formal sections.
   - Add Mealy finite state machine implementation.
   - Add eDSL transition system.
   - Add traffic light controller example.
   - Add unit tests for lab 3.
   - Add Hypothesis property-based tests.
   - Update README for lab 3.
- 26.05.2026 - 0
   - Initial

## Design notes

- eDSL approach:
  The system uses an embedded domain-specific language implemented
  directly in Python. FSM transitions are described using chained
  method calls, making the computational process compact and readable.

- Mealy finite state machine:
  Outputs depend on both the current state and the input event.
  Each transition contains:
  source state, event, target state, and output action.

- Validation:
  The implementation uses decorator-based validation to prevent
  invalid FSM definitions and incorrect runtime operations.

- Computational trace:
  Every computational step is stored as a trace record, allowing
  analysis and debugging of the execution process.

- Logging:
  Python standard logging is used to record runtime computational
  process execution and state transitions.

- Visualization:
  The FSM can be exported into GraphViz DOT format and Markdown
  tables for visualization and documentation purposes.

- Traffic light example:
  The traffic light controller demonstrates a physical system with
  timer-based events, pedestrian requests, and emergency handling.

- Property-based testing:
  Hypothesis is used to verify FSM behavior under multiple generated
  input sequences and validate computational process properties.
