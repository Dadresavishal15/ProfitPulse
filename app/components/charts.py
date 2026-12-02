"""Chart helpers for ProfitPulse."""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def line_chart(df, x, y, title):
    fig = px.line(df, x=x, y=y, title=title, markers=True)
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), height=360)
    return fig


def bar_chart(df, x, y, title, orientation="v"):
    fig = px.bar(df, x=x, y=y, title=title, orientation=orientation)
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), height=360)
    return fig


def scatter_chart(df, x, y, size=None, color=None, title=""):
    fig = px.scatter(df, x=x, y=y, size=size, color=color, title=title, hover_name=df.columns[0] if len(df.columns) else None)
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), height=380)
    return fig


def pie_chart(df, names, values, title):
    fig = px.pie(df, names=names, values=values, title=title, hole=0.45)
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20), height=360)
    return fig
