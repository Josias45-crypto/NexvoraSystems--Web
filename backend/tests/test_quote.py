import pytest

from app.quote import calcular_rango, redondear_decena


def test_redondeo_a_decenas():
    assert redondear_decena(1874) == 1870
    assert redondear_decena(1875) == 1880  # mitades hacia arriba
    assert redondear_decena(3098.25) == 3100
    assert redondear_decena(0) == 0


def test_servicio_simple_sin_extras():
    r = calcular_rango(2200, [], 1.0, 15)
    assert (r.minimo, r.estimado, r.maximo) == (1870, 2200, 2530)


def test_extras_y_complejidad_media():
    # (2200 + 500) × 1.35 = 3645 → ±15% = 3098.25 / 4191.75
    r = calcular_rango(2200, [500], 1.35, 15)
    assert (r.minimo, r.estimado, r.maximo) == (3100, 3650, 4190)


def test_varios_extras_complejidad_compleja():
    # (6500 + 1000 + 650 + 400) × 1.7 = 14535 → 12354.75 / 16715.25
    r = calcular_rango(6500, [1000, 650, 400], 1.7, 15)
    assert (r.minimo, r.estimado, r.maximo) == (12350, 14540, 16720)


def test_multiplicador_aplica_tambien_a_extras():
    con = calcular_rango(1200, [300], 1.7, 0)
    assert con.estimado == redondear_decena((1200 + 300) * 1.7)  # 2550


def test_porcentaje_cero_da_rango_puntual():
    r = calcular_rango(1200, [], 1.0, 0)
    assert r.minimo == r.estimado == r.maximo == 1200


def test_porcentaje_configurable():
    r = calcular_rango(1000, [], 1.0, 20)
    assert (r.minimo, r.maximo) == (800, 1200)


@pytest.mark.parametrize(
    "args",
    [(-1, [], 1.0, 15), (1000, [-5], 1.0, 15), (1000, [], 0, 15), (1000, [], 1.0, 100)],
)
def test_parametros_invalidos(args):
    with pytest.raises(ValueError):
        calcular_rango(*args)
