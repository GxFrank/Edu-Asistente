from eduasistente import auth


def test_registro_y_login(tmp_path, monkeypatch):
    archivo = tmp_path / "usuarios.txt"
    monkeypatch.setattr(auth, "ARCHIVO_USUARIOS", archivo)

    ok, mensaje = auth.registrar_usuario("Ana Pérez", "ANA@example.com", "clave123")
    assert ok
    assert "Cuenta creada" in mensaje
    usuario = auth.iniciar_sesion("ana@example.com", "clave123")
    assert usuario["nombre"] == "Ana Pérez"

    contenido = archivo.read_text(encoding="utf-8")
    assert "clave123" not in contenido


def test_no_permite_correo_repetido(tmp_path, monkeypatch):
    monkeypatch.setattr(auth, "ARCHIVO_USUARIOS", tmp_path / "usuarios.txt")
    assert auth.registrar_usuario("Ana", "ana@example.com", "clave123")[0]
    ok, mensaje = auth.registrar_usuario("Otra", "ana@example.com", "otra123")
    assert not ok
    assert "Ya existe" in mensaje


def test_password_invalida():
    assert auth.validar_datos("Ana", "ana@example.com", "123") is not None
