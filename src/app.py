from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from llm import ask_openrouter
from metrics import (
    categorias_mais_vendidas,
    clientes_unicos,
    receita_por_canal,
    receita_por_mes,
    receita_total,
    taxa_cancelamento,
    ticket_medio,
    total_pedidos,
)

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
CSV_PATH = PROJECT_DIR / "data_processed" / "sales_clean.csv"

# Paleta Executivo (Azul) sobre fundo Branco Gelo
PRIMARY_BLUE = "#0284C7"
ACCENT_BLUE = "#0EA5E9"
DARK_BLUE = "#0369A1"
AREA_FILL = "rgba(14, 165, 233, 0.12)"
TEXT_PRIMARY = "#0F172A"
TEXT_MUTED = "#475569"
GRID_COLOR = "#E2E8F0"
BAR_SEQUENCE = ["#0369A1", "#0284C7", "#0EA5E9", "#38BDF8", "#7DD3FC"]
FONT_FAMILY = "Inter, -apple-system, BlinkMacSystemFont, sans-serif"

CUSTOM_CSS = """
<style>
html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}
[data-testid="stSidebar"] {
    border-right: 1px solid #E2E8F0;
}
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
}
[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF;
    border-color: #E2E8F0 !important;
    border-radius: 14px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
}
[data-testid="stChatMessage"] {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
    padding: 0.9rem 1.1rem;
}
[data-testid="stChatMessage"] p {
    font-size: 1.05rem;
    line-height: 1.65;
    color: #0F172A;
}
[data-testid="stChatInput"] textarea {
    font-size: 1rem;
}
</style>
"""


def format_brl(value: float) -> str:
    """Formata um número no padrão monetário brasileiro (R$ 1.234,56)."""
    formatted = f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {formatted}"


def format_pct(value: float) -> str:
    """Formata um percentual com vírgula decimal (12,3%)."""
    return f"{value:.1f}%".replace(".", ",")


def apply_base_plotly_layout(fig, height: int = 360):
    """Aplica o estilo visual Executivo Azul aos gráficos Plotly."""
    fig.update_layout(
        height=height,
        font={"family": FONT_FAMILY, "color": TEXT_MUTED, "size": 12},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin={"l": 16, "r": 16, "t": 16, "b": 16},
        xaxis={"showgrid": False, "linecolor": GRID_COLOR, "tickfont": {"color": TEXT_MUTED}},
        yaxis={"showgrid": True, "gridcolor": GRID_COLOR, "zeroline": False, "tickfont": {"color": TEXT_MUTED}},
        hoverlabel={
            "bgcolor": "#FFFFFF",
            "bordercolor": GRID_COLOR,
            "font": {"family": FONT_FAMILY, "color": TEXT_PRIMARY, "size": 12},
        },
        showlegend=False,
    )
    return fig


@st.cache_data
def load_data():
    df = pd.read_csv(CSV_PATH, sep=";", decimal=",")
    df.columns = df.columns.str.strip().str.lower()
    if "data" in df.columns:
        df["data"] = pd.to_datetime(df["data"], errors="coerce")
    return df


def data_chat(df: pd.DataFrame, active_filters: str):
    st.title(":material/forum: :blue[Converse com os dados]", anchor=False)
    st.caption(
        f"Pergunte sobre os indicadores calculados em Python. Escopo atual: {active_filters}."
    )

    messages = st.session_state.setdefault("data_chat_messages", [])
    if not messages:
        st.info(
            "Exemplos de perguntas: *\"Qual foi a receita total?\"*, "
            "*\"Qual mês faturou mais?\"*, *\"Qual a taxa de cancelamento?\"* "
            "ou *\"Qual foi a receita em 2025-01-02?\"*"
        )

    for message in messages:
        with st.chat_message(message["role"], avatar=message.get("avatar")):
            st.write(message["content"])

    if question := st.chat_input(
        "Faça uma pergunta sobre os dados",
        submit_mode="disable",
    ):
        messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant", avatar=":material/robot_2:"):
            with st.spinner("Consultando os dados..."):
                answer = ask_openrouter(question, df)
            st.write(answer)

        messages.append(
            {"role": "assistant", "content": answer, "avatar": ":material/robot_2:"}
        )


def main():
    st.set_page_config(
        page_title="DataPilot — Painel de Vendas",
        page_icon=":material/analytics:",
        layout="wide",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    df = load_data()

    with st.sidebar:
        st.markdown("### :material/analytics: :blue[DataPilot]")
        menu = st.radio("Navegação", ["Painel", "Chat"], label_visibility="collapsed")
        st.divider()
        st.subheader(":material/tune: Filtros")
        st.caption("Refine a visão do painel e das respostas do chat")

        categories = st.pills(
            "Categorias",
            sorted(df["categoria"].dropna().unique()),
            selection_mode="multi",
            width="stretch",
            key="categories",
        )

        channels = []
        if "canal" in df.columns:
            channels = st.pills(
                "Canal de venda",
                sorted(df["canal"].dropna().unique()),
                selection_mode="multi",
                width="stretch",
                key="channels",
            )

    filtered_df = df.copy()
    filter_labels = []
    if categories:
        filtered_df = filtered_df[filtered_df["categoria"].isin(categories)]
        filter_labels.append(f"categorias: {', '.join(categories)}")
    if channels:
        filtered_df = filtered_df[filtered_df["canal"].isin(channels)]
        filter_labels.append(f"canais: {', '.join(channels)}")
    active_filters = " | ".join(filter_labels) if filter_labels else "todos os dados"

    if menu == "Chat":
        if filtered_df.empty:
            st.warning("Nenhum pedido encontrado para os filtros selecionados.")
            return
        data_chat(filtered_df, active_filters)
        return

    with st.container(
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
    ):
        with st.container(gap="xxsmall"):
            st.title(":material/space_dashboard: :blue[DataPilot]", anchor=False)
            st.caption("Visão executiva consolidada das vendas por categoria, canal e período")
        st.badge("Executivo", icon=":material/monitoring:", color="blue")

    st.space("small")

    if filtered_df.empty:
        st.info("Nenhum pedido encontrado para os filtros selecionados. Ajuste as categorias ou canais na barra lateral.")
        return

    data = receita_por_mes(filtered_df)

    # Linha principal de KPIs
    revenue_panel, secondary_panel = st.columns([1.45, 1.55])
    revenue_panel.metric(
        ":blue-badge[:material/paid: Receita total]",
        format_brl(receita_total(filtered_df)),
        border=True,
        height=280,
        chart_data=data["receita"] if not data.empty else None,
        chart_type="area",
        delta_color="blue",
    )
    with secondary_panel:
        kpi_col1, kpi_col2 = st.columns(2)
        with kpi_col1:
            st.metric(
                ":blue-badge[:material/receipt_long: Pedidos]",
                f"{total_pedidos(filtered_df):,}".replace(",", "."),
                border=True,
                height=132,
            )
            st.metric(
                ":blue-badge[:material/group: Clientes únicos]",
                f"{clientes_unicos(filtered_df):,}".replace(",", "."),
                border=True,
                height=132,
            )
        with kpi_col2:
            st.metric(
                ":green-badge[:material/analytics: Ticket médio]",
                format_brl(ticket_medio(filtered_df)),
                border=True,
                height=132,
            )
            st.metric(
                ":red-badge[:material/cancel: Cancelamentos]",
                format_pct(taxa_cancelamento(filtered_df)),
                border=True,
                height=132,
            )

    st.space("small")

    # Gráfico principal: Receita por mês
    fig_month = px.line(data, x="mes", y="receita", markers=True)
    fig_month.update_traces(
        line={"color": PRIMARY_BLUE, "width": 3},
        marker={"color": DARK_BLUE, "size": 7, "line": {"color": "#FFFFFF", "width": 1.5}},
        fill="tozeroy",
        fillcolor=AREA_FILL,
        hovertemplate="<b>%{x}</b><br>Receita: R$ %{y:,.2f}<extra></extra>",
    )
    apply_base_plotly_layout(fig_month, height=340)
    fig_month.update_layout(hovermode="x unified", xaxis_title=None, yaxis_title=None)
    fig_month.update_yaxes(tickprefix="R$ ", tickformat="~s")

    with st.container(border=True):
        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
        ):
            st.subheader(":material/show_chart: Receita por mês", anchor=False)
            st.badge("Mensal", color="blue")

        st.plotly_chart(
            fig_month,
            width="stretch",
            config={"displayModeBar": False, "scrollZoom": False},
        )

    st.space("small")

    # Linha inferior: Categorias mais vendidas e Receita por canal
    col_cat, col_channel = st.columns(2)

    with col_cat:
        top = categorias_mais_vendidas(filtered_df)
        fig_cat = px.bar(
            top,
            x="categoria",
            y="quantidade",
            color="categoria",
            color_discrete_sequence=BAR_SEQUENCE,
            text="quantidade",
        )
        fig_cat.update_traces(
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0,
            hovertemplate="<b>%{x}</b><br>Unidades vendidas: %{y}<extra></extra>",
        )
        apply_base_plotly_layout(fig_cat, height=320)
        fig_cat.update_layout(xaxis_title=None, yaxis_title=None)

        with st.container(border=True):
            with st.container(
                horizontal=True,
                horizontal_alignment="distribute",
                vertical_alignment="center",
            ):
                st.subheader(":material/bar_chart: Categorias mais vendidas", anchor=False)
                st.badge("Quantidade", color="blue")

            st.plotly_chart(
                fig_cat,
                width="stretch",
                config={"displayModeBar": False, "scrollZoom": False},
            )

    with col_channel:
        if "canal" in filtered_df.columns:
            by_channel = receita_por_canal(filtered_df)
            fig_channel = px.bar(
                by_channel,
                x="receita",
                y="canal",
                orientation="h",
                text=[format_brl(v) for v in by_channel["receita"]],
            )
            fig_channel.update_traces(
                marker_color=ACCENT_BLUE,
                textposition="outside",
                cliponaxis=False,
                hovertemplate="<b>%{y}</b><br>Receita: R$ %{x:,.2f}<extra></extra>",
            )
            apply_base_plotly_layout(fig_channel, height=320)
            fig_channel.update_layout(
                xaxis_title=None,
                yaxis_title=None,
                margin={"l": 16, "r": 96, "t": 16, "b": 16},
            )
            fig_channel.update_xaxes(
                showgrid=True,
                gridcolor=GRID_COLOR,
                tickprefix="R$ ",
                tickformat="~s",
            )
            fig_channel.update_yaxes(showgrid=False, linecolor=GRID_COLOR)

            with st.container(border=True):
                with st.container(
                    horizontal=True,
                    horizontal_alignment="distribute",
                    vertical_alignment="center",
                ):
                    st.subheader(":material/storefront: Receita por canal", anchor=False)
                    st.badge("Canais", color="blue")

                st.plotly_chart(
                    fig_channel,
                    width="stretch",
                    config={"displayModeBar": False, "scrollZoom": False},
                )


if __name__ == "__main__":
    main()
