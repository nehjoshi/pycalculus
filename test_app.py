from app import Var, Const, Add, Mul, Exp, Div, Log, Sin, Cos
from pytest import fixture

@fixture
def x()-> Var:
    return Var(name="x")

class TestDifferentiation:
    def test_complex_multiplication(self, x) -> None:
        exp = Add(Add(Exp(x, Const(4)), Mul(Const(3), Exp(x, Const(2)))), Const(1))
        result = exp.diff().simplify().__str__()
        assert result == "(4 * (x ^ 3)) + (6 * x)"
        
    def test_constant_diff(self, x) -> None:
        const_expr = Const(7)
        result = const_expr.diff().simplify().__str__()
        assert result == "0"

    def test_variable_diff(self, x) -> None:
        result = x.diff().simplify().__str__()
        assert result == "1"
    
    def test_nested_mul(self, x) -> None:
        exp = Mul(Const(2), Mul(Const(3), x))  # 2*3*x
        result = exp.diff().simplify().__str__()
        assert result == "6"

    def test_div_derivative_simple(self, x) -> None:
        expr = Div(x, Const(2))
        result = expr.diff().simplify().__str__()
        # derivative of x/2 = 1/2
        assert result == "0.5"

    def test_div_derivative_quotient_rule(self, x) -> None:
        expr = Div(Add(x, Const(1)), x)  # (x+1)/x
        result = expr.diff().simplify().__str__()
        # derivative: (x*1 - (x+1)*1)/x^2 = (x - x -1)/x^2 = -1 / x^2
        assert result == "(-1 / (x ^ 2))"

    def test_div_nested_expression(self, x) -> None:
        expr = Div(Mul(Const(3), x), Add(x, Const(1)))  # 3x / (x+1)
        result = expr.diff().simplify().__str__()
        # derivative: ((x+1)*3 - 3x*1)/(x+1)^2 = (3x +3 -3x)/(x+1)^2 = 3 / (x+1)^2
        assert result == "(3 / ((x + 1) ^ 2))"
    
    def test_reciprocal(self, x) -> None:
        expr = Div(Const(1), x)  # 1/x
        result = expr.diff().simplify().__str__()
        # derivative: (0*x - 1*1)/x^2 = -1 / x^2
        assert result == "(-1 / (x ^ 2))"
    
    def test_log_derivative(self, x) -> None:
        expr = Log(Mul(Const(2), x))  # log(2x)
        result = expr.diff().simplify().__str__()
        # derivative: (2 / (2x)) = 1/x
        assert result == "(1 / x)"
    
    def test_sin_derivative(self, x) -> None:
        expr = Sin(Mul(Const(2), x)) # sin(2x)
        result = expr.diff().simplify().__str__()
        assert result == "(2 * cos((2 * x)))"

    def test_multiplication_by_parts(self, x) -> None:
        expr = Mul(x, Sin(x)) # x . sin(x)
        result = expr.diff().simplify().__str__()
        # expected: sin(x) + x.cos(x)
        assert result == "(x * cos(x)) + sin(x)"
