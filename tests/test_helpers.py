import compas_rhino


def test_unload_modules(monkeypatch):
    import sys
    from types import ModuleType

    monkeypatch.setitem(sys.modules, "example_host_plugin", ModuleType("example_host_plugin"))
    monkeypatch.setitem(sys.modules, "example_host_plugin.child", ModuleType("example_host_plugin.child"))
    removed = compas_rhino.unload_modules("example_host_plugin")
    assert set(removed) == {"example_host_plugin", "example_host_plugin.child"}
    assert "example_host_plugin" not in sys.modules
    assert "example_host_plugin.child" not in sys.modules
