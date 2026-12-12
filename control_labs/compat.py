"""Small public-API adapters for supported dependency releases.

Detect optional API capabilities instead of branching on package version strings.
"""

from inspect import signature

import streamlit as st


def plotly_chart(figure, **kwargs):
    """Fill the available width with both current and older Streamlit APIs."""
    parameters = signature(st.plotly_chart).parameters
    options = {"config": {"displaylogo": False}, **kwargs}
    if "width" in parameters:
        options.setdefault("width", "stretch")
    elif "use_container_width" in parameters:
        options.setdefault("use_container_width", True)
    return st.plotly_chart(figure, **options)
