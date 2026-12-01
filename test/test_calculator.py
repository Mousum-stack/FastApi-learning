import pytest
from calculator import add
    
@pytest.mark.parametrize("a, b, expected", [
    (2, 3, 5),
    (10, 20, 30),
    (0, 0, 0),
    (-2, 2, 0),
    (-5, -5, -10)
])
def test_add(a, b, expected):
    assert add(a, b) == expected