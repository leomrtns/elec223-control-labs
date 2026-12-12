"""Exercise supported chart capabilities without pinning a Streamlit release."""

from control_labs import compat


def test_chart_uses_current_width_api(monkeypatch):
    calls = []

    def chart(figure, *, width=None, config=None):
        calls.append((figure, width, config))

    monkeypatch.setattr(compat.st, "plotly_chart", chart)
    compat.plotly_chart("figure")
    assert calls == [("figure", "stretch", {"displaylogo": False})]


def test_chart_uses_older_container_width_api(monkeypatch):
    calls = []

    def chart(figure, *, use_container_width=False, config=None):
        calls.append((figure, use_container_width, config))

    monkeypatch.setattr(compat.st, "plotly_chart", chart)
    compat.plotly_chart("figure")
    assert calls == [("figure", True, {"displaylogo": False})]
