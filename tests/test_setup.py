import torch

import btc_rough_vol


def test_addition():
    assert 1 + 1 == 2


def test_functioning_package():
    assert btc_rough_vol.hello() == "Hello from btc-rough-vol!"





def test_torch_float64():
    x = torch.tensor([1.0, 2.0, 3.0], dtype=torch.float64)
    assert x.dtype == torch.float64
    torch.testing.assert_close(
        x.mean(), torch.tensor(2.0, dtype=torch.float64)
    )
