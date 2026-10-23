import ko_test


def test_addition():
    assert 1 + 1 == 2


def test_functioning_package():
    assert ko_test.hello() == "Hello from ko_risk!"


