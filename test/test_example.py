import pytest

def test_equal_or_not_equal():
    assert 3 == 3
    assert 3 != 1


def test_isinstance():
    assert isinstance("this is string", str)
    assert not isinstance("10", int)


def test_boolean():
    validated = True
    assert validated is True
    assert ("hello" == "world")  is False

def test_type():
    assert type("hello" is str)
    assert type("world" is not int)
    assert type(1==2)


def test_greater_less_than():
    assert 3 > 1
    assert 3 < 6


# def test_list():
#     num_list = [1,2,3, 4, 5]
#     any_list = [False, False, False]



class Student():
    def __init__(self, first_name:str, last_name:str, major:str, years:int):
        self.first_name = first_name
        self.last_name = last_name
        self.major = major
        self.years = years


@pytest.fixture
def default_employee():
    return Student("Ali", "Idris", "Computer Science", 3)

def test_person_initialization(default_employee):
    assert default_employee.first_name == "Ali", "First name should be 'ali'"
    assert default_employee.last_name == "Idris", "Last name should be 'idris'"
    assert default_employee.major == "Computer Science"
    assert default_employee.years == 3