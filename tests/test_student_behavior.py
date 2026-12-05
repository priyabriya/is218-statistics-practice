from calculator.factory import CalculationFactory

import pytest
from calculator.calculation import Calculation
from calculator.commands import LastCommand
from calculator.session import CalculatorSession


def test_student_adjust_applies_offset_before_scale():
    calculation = CalculationFactory.create("adjust", 4, offset=3, scale=2)
    assert calculation.get_result() == 14

###

def test_student_adjust_zero_scale_with_offset():
    calculation = CalculationFactory.create("adjust", 6, offset=4, scale=0)
    assert calculation.get_result() == 0


###

def test_student_span_handles_unsorted_duplicate_readings():
    calculation = CalculationFactory.create("span", 12, -4, 5, 12)
    assert calculation.get_result() == 16


def test_student_span_rejects_named_options():
    with pytest.raises(ValueError):
        CalculationFactory.create("span", 3, 9, unit=1)

###

def test_student_last_reuses_saved_result():
    calls = []

    def changing_reading(value):
        calls.append(value)
        return value + len(calls)

    session = CalculatorSession()
    calculation = Calculation([5], changing_reading)

    assert session.calculate(calculation) == 6
    assert LastCommand(session).execute() == "changing_reading 5.0 = 6.0000"
    assert LastCommand(session).execute() == "changing_reading 5.0 = 6.0000"
    assert calls == [5.0]