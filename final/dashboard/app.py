
import html
import re

import altair as alt
import pandas as pd
import streamlit as st

from db import run_query
from queries import (
    DAILY_COMMENT_ACTIVITY,
    DAILY_TOP_COMMENTERS,
    STORY_ENGAGEMENT,
    DIRECT_REPLIES,
)


st.set_page_config(
    page_title="Hacker News Analytics",
    page_icon="📊",
    layout="wide",
)


# --------------------------------------------------
# Helpers
# --------------------------------------------------

def clean_comment_text(value):
    """Display source HTML as readable plain text."""
    if not value:
        return "(No comment text)"

    text = str(value)
    text = re.sub(
        r"(?i)<br\s*/?>|</p>|</div>",
        "\n\n",
        text,
    )
    text = re.sub(r"<[^>]+>", "", text)
    text = html.unescape(text)

    return text.strip() or "(No comment text)"


# --------------------------------------------------
# View 1: Activity Trends
# --------------------------------------------------

def show_activity_trends():
    st.header("Activity Trends")
    st.caption(
        "Daily Hacker News comment activity · "
        "Project 2 running totals"
    )

    with st.spinner("Loading comment activity..."):
        activity = run_query(DAILY_COMMENT_ACTIVITY)

    if not activity:
        st.info("No comment activity found.")
        return

    df = pd.DataFrame(activity)
    df["day"] = pd.to_datetime(df["day"]).dt.date
    df = df.sort_values("day")

    start_day = df["day"].min()
    end_day = df["day"].max()

    selected_dates = st.date_input(
        "Select date range",
        value=(start_day, end_day),
        min_value=start_day,
        max_value=end_day,
    )

    if len(selected_dates) != 2:
        st.info("Select both a start and end date.")
        return

    selected_start, selected_end = selected_dates

    filtered = df[
        (df["day"] >= selected_start)
        & (df["day"] <= selected_end)
    ].copy()

    if filtered.empty:
        st.info("No comments found in the selected date range.")
        return

    total_comments = int(filtered["comment_count"].sum())
    peak_row = filtered.loc[filtered["comment_count"].idxmax()]

    m1, m2, m3 = st.columns(3)

    m1.metric("Comments in selected range", f"{total_comments:,}")
    m2.metric("Peak day", str(peak_row["day"]))
    m3.metric(
        "Peak daily comments",
        f"{int(peak_row['comment_count']):,}",
    )

    chart_df = filtered.copy()
    chart_df["day"] = pd.to_datetime(chart_df["day"])

    date_axis = alt.X(
        "day:T",
        title="Date",
        axis=alt.Axis(
            format="%b %d",
            tickCount={"interval": "day", "step": 1},
            labelAngle=-45,
        ),
    )

    st.subheader("Daily comment volume")

    daily_chart = (
        alt.Chart(chart_df)
        .mark_bar()
        .encode(
            x=date_axis,
            y=alt.Y(
                "comment_count:Q",
                title="Comments",
                scale=alt.Scale(zero=True),
            ),
            tooltip=[
                alt.Tooltip("day:T", format="%Y-%m-%d"),
                alt.Tooltip("comment_count:Q", format=","),
            ],
        )
        .properties(height=300)
    )

    st.altair_chart(daily_chart, width="stretch")

    st.subheader("Cumulative comment volume")

    cumulative_chart = (
        alt.Chart(chart_df)
        .mark_line(point=True)
        .encode(
            x=date_axis,
            y=alt.Y(
                "cumulative_comment_count:Q",
                title="Cumulative comments",
                scale=alt.Scale(zero=True),
            ),
            tooltip=[
                alt.Tooltip("day:T", format="%Y-%m-%d"),
                alt.Tooltip("cumulative_comment_count:Q", format=","),
            ],
        )
        .properties(height=300)
    )

    st.altair_chart(cumulative_chart, width="stretch")

    with st.expander("View underlying SQL results"):
        st.dataframe(
            filtered,
            width="stretch",
            hide_index=True,
        )


# --------------------------------------------------
# View 2: Top Contributors
# --------------------------------------------------

def show_top_contributors():
    st.header("Top Contributors")
    st.caption(
        "Daily top commenters · Project 2 RANK() window function"
    )

    with st.spinner("Loading contributor rankings..."):
        contributors = run_query(DAILY_TOP_COMMENTERS)

    if not contributors:
        st.info("No contributor ranking data found.")
        return

    df = pd.DataFrame(contributors)
    df["day"] = pd.to_datetime(df["day"]).dt.date

    available_days = sorted(df["day"].unique())

    selected_day = st.selectbox(
        "Select a day",
        options=available_days,
        index=len(available_days) - 1,
        format_func=lambda d: d.strftime("%B %d, %Y"),
    )

    leaders = df[df["day"] == selected_day].copy()
    leaders = leaders.sort_values(["daily_rank", "username"])

    st.subheader(f"Top commenters — {selected_day}")

    chart = (
        alt.Chart(leaders)
        .mark_bar()
        .encode(
            x=alt.X(
                "user_daily_comment_count:Q",
                title="Comments posted",
            ),
            y=alt.Y(
                "username:N",
                sort="-x",
                title="Username",
            ),
            tooltip=[
                alt.Tooltip("username:N", title="User"),
                alt.Tooltip(
                    "user_daily_comment_count:Q",
                    title="Comments",
                    format=",",
                ),
                alt.Tooltip("daily_rank:Q", title="Rank"),
            ],
        )
        .properties(height=260)
    )

    st.altair_chart(chart, width="stretch")

    st.dataframe(
        leaders[
            ["daily_rank", "username", "user_daily_comment_count"]
        ].rename(
            columns={
                "daily_rank": "Rank",
                "username": "Username",
                "user_daily_comment_count": "Comments",
            }
        ),
        width="stretch",
        hide_index=True,
    )

    st.caption(
        "Rankings use RANK(), so tied users may share a rank."
    )


# --------------------------------------------------
# View 3: Story Engagement
# --------------------------------------------------

def show_story_engagement():
    st.header("Story Engagement")
    st.caption(
        "Story points and cumulative distribution · "
        "Project 2 CUME_DIST()"
    )

    with st.spinner("Loading story engagement..."):
        stories = run_query(STORY_ENGAGEMENT)

    if not stories:
        st.info("No story engagement data found.")
        return

    df = pd.DataFrame(stories)
    df["dist"] = df["dist"].astype(float)

    threshold = st.slider(
        "Minimum cumulative percentile",
        min_value=50,
        max_value=99,
        value=95,
        step=1,
        format="%d%%",
    )

    matching = df[df["dist"] >= threshold / 100.0].copy()

    st.metric("Stories matching threshold", f"{len(matching):,}")

    if matching.empty:
        st.info("No stories match this percentile threshold.")
        return

    st.subheader("Top stories by points")

    top_stories = matching.nlargest(15, "points").copy()

    top_stories["display_title"] = (
        top_stories["title"]
        .fillna("(Untitled)")
        .astype(str)
    )

    chart = (
        alt.Chart(top_stories)
        .mark_bar()
        .encode(
            x=alt.X("points:Q", title="Points"),
            y=alt.Y(
                "display_title:N",
                sort="-x",
                title="Story",
            ),
            tooltip=[
                alt.Tooltip("display_title:N", title="Story"),
                alt.Tooltip("points:Q", title="Points"),
                alt.Tooltip(
                    "dist:Q",
                    title="Cumulative percentile",
                    format=".1%",
                ),
            ],
        )
        .properties(height=440)
    )

    st.altair_chart(chart, width="stretch")

    with st.expander("View matching stories"):
        st.dataframe(
            matching[["item_id", "title", "points", "dist"]],
            width="stretch",
            hide_index=True,
        )


# --------------------------------------------------
# View 4: Discussion Explorer
# --------------------------------------------------

def search_parent():
    st.session_state.explorer_parent_id = int(
        st.session_state.explorer_input
    )


def navigate_to_comment(comment_id):
    st.session_state.explorer_parent_id = int(comment_id)
    st.session_state.explorer_input = int(comment_id)


def show_discussion_explorer():
    st.header("Discussion Explorer")
    st.caption(
        "Explore direct replies · Project 3 indexed parent lookup"
    )

    if "explorer_parent_id" not in st.session_state:
        st.session_state.explorer_parent_id = 38842975

    if "explorer_input" not in st.session_state:
        st.session_state.explorer_input = 38842975

    st.number_input(
        "Enter a Hacker News parent item ID",
        min_value=1,
        step=1,
        key="explorer_input",
    )

    st.button(
        "Search direct replies",
        on_click=search_parent,
    )

    selected_parent = st.session_state.explorer_parent_id

    st.caption(
        f"Showing direct replies to item {selected_parent}"
    )

    with st.spinner("Loading replies from PostgreSQL..."):
        replies = run_query(
            DIRECT_REPLIES,
            (selected_parent,),
        )

    if not replies:
        st.info("No direct replies found for this parent item.")
        return

    df = pd.DataFrame(replies)

    st.metric("Direct replies", f"{len(df):,}")

    st.dataframe(
        df[["item_id", "username", "created_at", "parent_id"]],
        width="stretch",
        hide_index=True,
    )

    selected_comment = st.selectbox(
        "Select a comment to inspect",
        options=df["item_id"].tolist(),
        format_func=lambda item_id: f"Comment {item_id}",
    )

    selected_row = df[
        df["item_id"] == selected_comment
    ].iloc[0]

    st.subheader("Selected comment")

    st.write(f"**Author:** {selected_row['username']}")
    st.write(f"**Created:** {selected_row['created_at']}")
    st.write(f"**Comment ID:** {selected_comment}")

    st.text(clean_comment_text(selected_row["text"]))

    st.button(
        "Explore replies to this comment",
        on_click=navigate_to_comment,
        args=(int(selected_comment),),
    )


# --------------------------------------------------
# Application navigation
# --------------------------------------------------

st.sidebar.title("Hacker News Analytics")
st.sidebar.caption("COP 5725 · Final Project")

view = st.sidebar.radio(
    "Navigation",
    [
        "Activity Trends",
        "Top Contributors",
        "Story Engagement",
        "Discussion Explorer",
    ],
)

st.sidebar.divider()
st.sidebar.caption(
    "Data: capped January 2024 Hacker News slice"
)

# Show only the selected view.
try:
    if view == "Activity Trends":
        show_activity_trends()

    elif view == "Top Contributors":
        show_top_contributors()

    elif view == "Story Engagement":
        show_story_engagement()

    elif view == "Discussion Explorer":
        show_discussion_explorer()

except Exception as exc:
    st.error("Unable to load this dashboard view.")
    st.exception(exc)
