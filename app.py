from math import log

class Expr:
    """ Base class for symbolic expressions. """
    def diff(self) -> "Expr":
        raise NotImplementedError("Derivative not implemented for base Expr")
    
    def simplify(self) -> "Expr":
        raise NotImplementedError("Simplify not implemented for base Expr")


class Const(Expr):
    """ A constant value in a symbolic expression. """
    def __init__(self, value: float):
        self.value = value
    
    def diff(self):
        return Const(0)
    
    def simplify(self):
        return self

    def __str__(self):
        return str(self.value)

class Var(Expr):
    """ A variable in a symbolic expression. """
    def __init__(self, name: str = "x"):
        self.name = name
    
    def diff(self):
        return Const(1)
    
    def simplify(self):
        return self

    def __str__(self):
        return self.name

class Add(Expr):
    """ An addition operation in a symbolic expression. """
    def __init__(self, left: Expr, right: Expr):
        self.left = left
        self.right = right
    
    def diff(self):
        return Add(self.left.diff(), self.right.diff())
    
    def simplify(self):
        left = self.left.simplify()
        right = self.right.simplify()
        if isinstance(left, Const) and left.value == 0:
            return right
        if isinstance(right, Const) and right.value == 0:
            return left
        if isinstance(left, Const) and isinstance(right, Const):
            return Const(left.value + right.value)
        # Handle x + (-c) = x - c where c is positive  
        if isinstance(right, Const) and right.value < 0:
            return Sub(left, Const(-right.value)).simplify()
        return Add(left, right)

    def __str__(self):
        return f"{self.left} + {self.right}"

class Sub(Expr):
    """ A subtraction operation in a symbolic expression. """
    def __init__(self, left: Expr, right: Expr):
        self.left = left
        self.right = right
    
    def simplify(self):
        left = self.left.simplify()
        right = self.right.simplify()
        if isinstance(right, Const) and right.value == 0:
            return left
        if isinstance(left, Const) and isinstance(right, Const):
            return Const(left.value - right.value)
        # Handle x - x = 0
        if str(left) == str(right):
            return Const(0)
        # Handle commutative subtraction: (a * b) - (b * a) = 0
        if isinstance(left, Mul) and isinstance(right, Mul):
            # Check if they're the same multiplication (commutative)
            if ((str(left.left) == str(right.left) and str(left.right) == str(right.right)) or
                (str(left.left) == str(right.right) and str(left.right) == str(right.left))):
                return Const(0)
        # Handle (a + b) - a = b or (a + b) - b = a (commutative)
        if isinstance(left, Add):
            if str(left.left) == str(right):
                return left.right.simplify()
            if str(left.right) == str(right):
                return left.left.simplify()
            # Check commutative case for multiplication in additions
            if isinstance(left.left, Mul) and isinstance(right, Mul):
                if ((str(left.left.left) == str(right.left) and str(left.left.right) == str(right.right)) or
                    (str(left.left.left) == str(right.right) and str(left.left.right) == str(right.left))):
                    return left.right.simplify()
            if isinstance(left.right, Mul) and isinstance(right, Mul):
                if ((str(left.right.left) == str(right.left) and str(left.right.right) == str(right.right)) or
                    (str(left.right.left) == str(right.right) and str(left.right.right) == str(right.left))):
                    return left.left.simplify()
        # Handle subtraction of addition: a - (b + c) = a - b - c
        if isinstance(right, Add):
            return Sub(Sub(left, right.left), right.right).simplify()
        # Handle x - (-c) = x + c where c is positive
        if isinstance(right, Const) and right.value < 0:
            return Add(left, Const(-right.value)).simplify()
        return Sub(left, right)
    
    def diff(self):
        return Sub(self.left.diff(), self.right.diff())

    def __str__(self):
        return f"({self.left} - {self.right})"

class Mul(Expr):
    """ A multiplication operation in a symbolic expression. """
    def __init__(self, left: Expr, right: Expr):
        self.left = left
        self.right = right
    
    def diff(self):
        return Add(Mul(self.left, self.right.diff()), Mul(self.left.diff(), self.right))
    
    def simplify(self):
        left = self.left.simplify()
        right = self.right.simplify()
        if isinstance(left, Const) and left.value == 0:
            return Const(0)
        if isinstance(right, Const) and right.value == 0:
            return Const(0)
        if isinstance(left, Const) and left.value == 1:
            return right
        if isinstance(right, Const) and right.value == 1:
            return left
        if isinstance(left, Const) and isinstance(right, Const):
            return Const(left.value * right.value)
        
        if isinstance(left, Add) and isinstance(right, Const):
            return Add(Mul(left.left, right), Mul(left.right, right)).simplify()
        if isinstance(right, Add) and isinstance(left, Const):
            return Add(Mul(left, right.left), Mul(left, right.right)).simplify()
        
        if isinstance(left, Const) and isinstance(right, Mul) and isinstance(right.left, Const):
            return Mul(Const(left.value * right.left.value), right.right).simplify()

        if isinstance(right, Const) and isinstance(left, Mul) and isinstance(left.left, Const):
            return Mul(Const(right.value * left.left.value), left.right).simplify()
        return Mul(left, right)
        

    def __str__(self):
        if isinstance(self.right, Const) and not isinstance(self.left, Const):
            return f"({self.right} * {self.left})"
        return f"({self.left} * {self.right})"

class Div(Expr):
    """ A divison operation in a symbolic expression. """
    def __init__(self, num: Expr, denom: Expr):
        self.num = num
        self.denom = denom
    
    def diff(self):
        num_diff = self.num.diff()
        denom_diff = self.denom.diff()
        num = Sub(Mul(self.denom, num_diff), Mul(self.num, denom_diff))
        denom = Exp(self.denom, Const(2))
        return Div(num, denom)
    
    def simplify(self):
        num = self.num.simplify()
        denom = self.denom.simplify()
        if isinstance(denom, Const) and isinstance(num, Const):
            return Const(num.value / denom.value)
        if isinstance(denom, Const) and denom.value == 1:
            return num
        if isinstance(num, Const) and num.value == 0:
            return Const(0)
        # Handle division where num and denom have common factors: (a * b) / a = b or (a * b) / b = a
        if isinstance(num, Mul):
            if isinstance(denom, Var):
                if str(num.left) == str(denom):
                    return num.right.simplify()
                if str(num.right) == str(denom):
                    return num.left.simplify()
        
        # Handle division where num and denom have common factors in multiplication: 
        # (a * b) / (a * c) = b / c or (a * b) / (c * a) = b / c
        if isinstance(denom, Mul):
            if isinstance(num, Var):
                if str(denom.left) == str(num):
                    return Div(Const(1), denom.right).simplify()
                if str(denom.right) == str(num):
                    return Div(Const(1), denom.left).simplify()
        
        # Handle cases where num and denom are the same: x / x = 1
        if str(num) == str(denom):
            return Const(1)
        
        # Handle cases of num and denom having a common const factor
        # Example (2 * x) / 2 = x or (x * 2) / 2 = x
        if isinstance(num, Mul) and isinstance(denom, Const):
            if isinstance(num.left, Const) and num.left.value == denom.value:
                return num.right.simplify()
            if isinstance(num.right, Const) and num.right.value == denom.value:
                return num.left.simplify()
        
        if isinstance(denom, Mul) and isinstance(num, Const):
            if isinstance(denom.left, Const) and denom.left.value == num.value:
                return Div(Const(1), denom.right).simplify()
            if isinstance(denom.right, Const) and denom.right.value == num.value:
                return Div(Const(1), denom.left).simplify()

        
        return Div(num, denom)
        
    def __str__(self):
        return f"({self.num} / {self.denom})"

class Exp(Expr):
    """ An exponentiation operation in a symbolic expression. """
    def __init__(self, base: Expr, exponent: Const):
        self.base = base
        self.exponent = exponent
    
    def diff(self):
        new_exponent = Const(self.exponent.value - 1)
        return Mul(Const(self.exponent.value), Exp(self.base, new_exponent))
    
    def simplify(self):
        base = self.base.simplify()
        exponent = self.exponent
        if (exponent.value == 1):
            return base
        if (exponent.value == 0):
            return Const(1)
        # Handle constant base raised to constant power
        if isinstance(base, Const):
            return Const(base.value ** exponent.value)
        return Exp(base, exponent)

    def __str__(self): 
        # Add parentheses around base if it's a complex expression
        if isinstance(self.base, (Add, Sub, Mul, Div)):
            return f"(({self.base}) ^ {self.exponent})"
        return f"({self.base} ^ {self.exponent})"

class Log(Expr):
    """ A logarithm operation in a symbolic expression. """
    def __init__(self, func: Expr):
        self.func = func
    
    def diff(self):
        return Div(self.func.diff(), self.func)
    
    def simplify(self):
        func = self.func.simplify()
        if isinstance(func, Const):
            return Const(log(func.value))
        return Log(func)
    
    def __str__(self):
        return f"log({self.func})"

class Sin(Expr):
    """ A sinusoidal operation in a symbolic expression. """
    def __init__(self, func: Expr):
        self.func = func
    
    def diff(self):
        if isinstance(self.func, Const):
            return 1
        return Mul(Cos(self.func), self.func.diff())
    
    def simplify(self):
        func = self.func.simplify()
        return Sin(func)
    
    def __str__(self):
        return f"sin({self.func})"


class Cos(Expr):
    """ A cosinusoidal operation in a symbolic expression. """
    def __init__(self, func: Expr):
        self.func = func
    
    def diff(self):
        if isinstance(self.func, Const):
            return 1
        return Mul(Cos(self.func), Mul(self.func.diff(), Const(-1)))
    
    def simplify(self):
        func = self.func.simplify()
        return Cos(func)
    
    def __str__(self):
        return f"cos({self.func})"

