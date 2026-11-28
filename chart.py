"""Plotly line of the arc across every cycle."""
import plotly.graph_objects as go

GOLD = "#E8C36A"
VIOLET = "#9B7BFF"
BG = "#0B0814"


def arc_figure(cycles, mark_id=None):
    xs = list(range(1, len(cycles) + 1))
    ys = [c["arc"] for c in cycles]
    names = [
        f"{c['label']}<br>Book {c['book']}, "
        f"Ch. {c['chapter']}<br>arc {c['arc']}"
        for c in cycles
    ]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=xs, y=ys, mode="lines+markers",
        line=dict(color=VIOLET, width=2,
                  shape="spline"),
        marker=dict(size=6, color=GOLD),
        hovertext=names, hoverinfo="text",
        name="arc",
    ))
    if mark_id is not None:
        x = mark_id + 1
        y = cycles[mark_id]["arc"]
        for size, op in ((46, 0.12), (30, 0.25),
                         (16, 0.9)):
            fig.add_trace(go.Scatter(
                x=[x], y=[y], mode="markers",
                marker=dict(size=size, color=GOLD,
                            opacity=op),
                hoverinfo="skip", showlegend=False,
            ))
    reps = [
        i + 1 for i, c in enumerate(cycles)
        if c["label"] == "Repentance 13"
    ]
    for x in reps[:1]:
        fig.add_vline(
            x=x, line_dash="dot",
            line_color="rgba(232,195,106,0.4)",
        )
    fig.update_layout(
        paper_bgcolor=BG, plot_bgcolor=BG,
        font=dict(color="#EDE6D6", family="serif"),
        height=320, showlegend=False,
        margin=dict(l=40, r=10, t=10, b=40),
        xaxis=dict(title="cycle in the book",
                   showgrid=False, zeroline=False),
        yaxis=dict(
            range=[-1.1, 1.1], showgrid=False,
            tickvals=[-1, 0, 1],
            ticktext=["darkness", "longing", "light"],
            zeroline=True,
            zerolinecolor="rgba(155,123,255,0.25)",
        ),
    )
    return fig
